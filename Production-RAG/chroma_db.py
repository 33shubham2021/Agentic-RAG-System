import chromadb

# Initilizing dbin persistent mode
client = chromadb.PersistentClient("./chroma_db")

# creating the collection 
collection = client.get_or_create_collection(
    name="emails"
)

# adding documents in the DB (collection)
collection.add(
    ids=["1", "2", "3"],
    documents=[
        "Interview scheduled on Monday",
        "Salary credited today",
        "Interview with Trellix scheduled on Saturday"
    ]
)

# Query
results = collection.query(
    query_texts=["When is my interview?"],
    n_results=2
)

print(results)