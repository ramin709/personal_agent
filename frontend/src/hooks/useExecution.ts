
import { useState, useCallback, useRef, useEffect } from 'react';

import type {
    ExecutionStatus,
    ExecutionEventType,
    ExecutionSnapshot,
    ReceivedExecutionEvent
} from '../types/execution';

import { apiRequest, API_BASE_URL } from '../services/api/apiClient';
import type { StoredMemory } from '../types/memory';

const EVENT_TYPES: ExecutionEventType[] = [
    'execution.started',
    'execution.failed',
    'execution.completed',
    'execution.cancelled',
    'step.started',
    'step.failed',
    'step.completed',
    'planning.started',
    'planning.completed',
    'critic.started',
    'critic.completed',
    'replanning.started',
    'replanning.completed',
    'memory.retrieval.started',
    'memory.retrieval.completed',
    'memory.storage.started',
    'memory.storage.completed',
    'state.updated'
];

type ConnectionStatus = 'disconnected' | 'connecting' | 'connected' | 'reconnecting';

type UseExecutionOptions = {
    onFinished?: (status: ExecutionStatus) => void;
};

export const useExecution = ({ onFinished }: UseExecutionOptions = {}) => {
    const [status, setStatus] = useState<ExecutionStatus | null>(null);
    const [connectionStatus, setConnectionStatus] =
        useState<ConnectionStatus>('disconnected');

    const [events, setEvents] = useState<ReceivedExecutionEvent[]>([]);
    const [storedMemories, setStoredMemories] = useState<StoredMemory[]>([]);
    const [snapshot, setSnapshot] = useState<ExecutionSnapshot | null>(null);
    const [lastSequence, setLastSequence] = useState(0);
    const [error, setError] = useState<string | null>(null);

    const eventSourceRef = useRef<EventSource | null>(null);
    const executionIdRef = useRef<string | null>(null);
    const lastSequenceRef = useRef(0);
    const generationRef = useRef(0);
    const onFinishedRef = useRef(onFinished);
    const finishedRef = useRef(false);

    // Keep the latest callback without recreating the connection.
    useEffect(() => {
        onFinishedRef.current = onFinished;
    }, [onFinished]);

    const closeConnection = useCallback(() => {
        eventSourceRef.current?.close();
        eventSourceRef.current = null;
        setConnectionStatus('disconnected');
    }, []);

    const stopExecution = useCallback(() => {
        generationRef.current += 1;
        closeConnection();
        executionIdRef.current = null;
    }, [closeConnection]);

    

    const loadSnapshot = useCallback(async (executionId: string) => {
        try {
            const data = await apiRequest<ExecutionSnapshot>(
                `/executions/${executionId}/snapshot`
            );

            if (executionIdRef.current !== executionId) return;

            setSnapshot(data);
            setStatus(data.status);

        } catch (err) {
            // A snapshot may not exist yet when execution has just started.
            // SSE can still provide the events and later snapshots.
        }
    }, []);

    const connect = useCallback((executionId: string) => {
        closeConnection();

        const generation = generationRef.current;
        const sequence = lastSequenceRef.current;

        const url =
            `${API_BASE_URL}/executions/${executionId}/events` +
            `?last_sequence=${sequence}`;

        setConnectionStatus('connecting');

        const source = new EventSource(url);
        eventSourceRef.current = source;

        source.onopen = () => {
            if (generation !== generationRef.current) return;
            setConnectionStatus('connected');
        };

        source.onerror = () => {
            if (generation !== generationRef.current) return;

            // Native EventSource will attempt to reconnect automatically.
            if (source.readyState === EventSource.CONNECTING) {
                setConnectionStatus('reconnecting');
            } else if (source.readyState === EventSource.CLOSED) {
                setConnectionStatus('disconnected');
                setError('SSE connection closed.');
            }
        };

        EVENT_TYPES.forEach((eventType) => {
            source.addEventListener(eventType, (rawEvent: Event) => {
                if (generation !== generationRef.current) return;

                const event = rawEvent as MessageEvent<string>;

                try {
                    const data = JSON.parse(event.data) as Record<string, unknown>;
                    const sequence = Number(event.lastEventId);

                    if (sequence <= lastSequenceRef.current) return;

                    lastSequenceRef.current = sequence;
                    setLastSequence(sequence);

                    const receivedEvent: ReceivedExecutionEvent = {
                        type: eventType,
                        sequence,
                        data
                    };

                    setEvents(current => [...current, receivedEvent]);

                    switch (eventType) {
                        case 'execution.started':
                            setStatus('running');
                            break;

                        case 'state.updated': {
                            const updatedSnapshot =
                                data.snapshot as ExecutionSnapshot | undefined;

                            if (updatedSnapshot) {
                                setSnapshot(updatedSnapshot);
                                setStatus(updatedSnapshot.status);
                            }
                            break;
                        }

                        case 'execution.completed':
                            finish('completed');
                            break;

                        case 'execution.failed':
                            finish('failed');
                            break;

                            case 'memory.storage.completed': {
                                const memories = data.memories as StoredMemory[] | undefined;
                            
                                if (memories) {
                                    setStoredMemories(memories);
                                }
                            
                                break;
                            }

                        case 'execution.cancelled':
                            finish('cancelled');
                            break;
                    }

                } catch {
                    setError(`Could not parse event: ${eventType}`);
                }
            });
        });

        function finish(finalStatus: ExecutionStatus) {
            setStatus(finalStatus);

            if (finishedRef.current) return;

            finishedRef.current = true;
            source.close();

            if (eventSourceRef.current === source) {
                eventSourceRef.current = null;
                setConnectionStatus('disconnected');
            }

            onFinishedRef.current?.(finalStatus);
        }
    }, [closeConnection]);

    const startExecution = useCallback(async (executionId: string) => {
        stopExecution();
        setStoredMemories([])

        const generation = generationRef.current;

        executionIdRef.current = executionId;
        lastSequenceRef.current = 0;
        finishedRef.current = false;

        setStatus('queued');
        setConnectionStatus('connecting');
        setEvents([]);
        setSnapshot(null);
        setLastSequence(0);
        setError(null);

        await loadSnapshot(executionId);

        if (generation !== generationRef.current) return;

        connect(executionId);
    }, [connect, loadSnapshot, stopExecution]);

    const reconnect = useCallback(() => {
        const executionId = executionIdRef.current;

        if (!executionId || finishedRef.current) return;

        connect(executionId);
    }, [connect]);

    useEffect(() => {
        return () => {
            generationRef.current += 1;
            eventSourceRef.current?.close();
        };
    }, []);

    return {
        status,
        connectionStatus,
        events,
        snapshot,
        lastSequence,
        error,
        storedMemories,
        startExecution,
        stopExecution,
        reconnect,
        loadSnapshot
    };
};
