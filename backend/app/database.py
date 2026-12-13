from pymongo import AsyncMongoClient
import asyncio
import os

class Database:
    def __init__(self):
        self.client = None
        self.db = None

    async def connect(self):
        mongo_uri = os.getenv("MONGO_URI")
        db_name = os.getenv("MONGO_DB_NAME", "personal_agent")

        self.client = AsyncMongoClient(mongo_uri)
        self.db = self.client[db_name]

        await self.client.admin.command("ping")

        print("MongoDB connected successfully!")

    async def close(self):
        if self.client:
            await self.client.close()

    @property
    def conversations(self):
        return self.db["conversations"]
    
    @property
    def messages(self):
        return self.db["messages"]

database = Database()



""" 
async def main():
    try:
        await database.connect()

        print("Database:", database.db.name)
        print("Connection successful!")

    finally:
        await database.close()

if __name__ == "__main__":
    asyncio.run(main()) """
