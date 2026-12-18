export interface RetrievedMemory {
    content: string;
    metadata: {
        goal: string;
        importance: number;
        lesson: string;
        memory_type: 'user_profile' | 'experience';
        source: string;
    };
    score: number;
}

export interface StoredMemory {
    content: string;
    memory_type: 'user_profile' | 'experience';
    source: string;
    metadata: {
        importance: number;
        goal: string;
    };
}