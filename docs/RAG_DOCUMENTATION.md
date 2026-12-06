# RAG System Documentation

## 1. System Overview

This project implements a Retrieval-Augmented Generation (RAG) system for a Finnish pet welfare assistant. The purpose of the system is to provide reliable and grounded answers about responsible pet ownership, animal welfare requirements, identification and registration, vaccination guidance, and Finnish animal welfare legislation.

Instead of relying only on the language model's internal knowledge, the system retrieves relevant information from a curated knowledge base containing official Finnish sources. The retrieved information is provided as context to the language model, allowing it to generate answers based on verified documents.

The knowledge base focuses on:

- Finnish animal welfare regulations
- Pet ownership responsibilities
- Dog and cat identification and registration
- Vaccination recommendations
- Responsible pet acquisition

---

# 2. Knowledge Sources

The RAG knowledge base consists of official Finnish sources selected for their reliability and relevance to pet ownership and welfare.

## Ruokavirasto: Dogs, Cats and Ferrets – Identification and Registration

Source:
https://www.ruokavirasto.fi/en/animals/animal-keeping-identification-and-registration/animal-identification/dogs-cats-and-ferrets/

This source provides information about Finnish identification and registration requirements for companion animals.

Covered topics:

- Dog registration requirements
- Cat registration requirements
- Microchipping
- Responsibilities of animal keepers
- Identification obligations

Example questions supported:

- "Do I need to register my cat in Finland?"
- "When does my dog need to be identified?"
- "Who is responsible for registering a pet?"

---

## Ruokavirasto: Checklist for Buying a Pet Online

Source:
https://www.ruokavirasto.fi/en/animals/pets-and-hobby-animals/frequently-asked-questions-about-animal-welfare/checklist-for-buying-a-pet-online/

This source provides guidance for responsible pet purchasing and helps users recognize risks related to online pet sales.

Covered topics:

- Choosing a responsible seller
- Checking animal documentation
- Avoiding illegal pet trade
- Questions to ask before purchasing an animal

Example questions supported:

- "What should I check before buying a puppy online?"
- "How can I identify a responsible breeder?"

---

## Ruokavirasto: Cat Vaccination Recommendations

Source:
https://www.ruokavirasto.fi/elaimet/elainlaakarit/palvelut-elainlaakareille/rokoteneuvonta/elainlajikohtaiset-rokotteet-ja-rokotussuosituksia/kissarokotteet/

This source provides vaccination guidance for cats.

Covered topics:

- Recommended vaccines
- Disease prevention
- Vaccination practices

---

## Ruokavirasto: Dog Vaccination Recommendations

Source:
https://www.ruokavirasto.fi/elaimet/elainlaakarit/palvelut-elainlaakareille/rokoteneuvonta/elainlajikohtaiset-rokotteet-ja-rokotussuosituksia/koirien-rokotteet/

This source provides vaccination guidance for dogs.

Covered topics:

- Recommended dog vaccines
- Disease prevention
- Vaccination schedules

---

## Finlex: Animal Welfare Act 693/2023

Source:
https://www.finlex.fi/fi/lainsaadanto/2023/693

The Animal Welfare Act provides legally authoritative information about animal welfare obligations in Finland.

The following sections were included:

- Section 6: Animal welfare requirements
- Section 7: General requirements for animal care
- Section 8: Taking care of animals
- Sections 20–24: Requirements related to animal keeping
- Sections 33–37: Treatment and handling of animals

These sections support questions related to:

- Owner responsibilities
- Providing appropriate care
- Preventing unnecessary suffering
- Animal living conditions
- Legal obligations of animal keepers

---

# 3. Data Processing Pipeline

The collected documents are processed before being stored in the knowledge base.

The processing pipeline consists of:

1. Document collection  
2. Text extraction  
3. Text cleaning  
4. Document chunking  
5. Embedding generation  
6. Vector database storage

Documents are divided into smaller chunks because retrieving smaller relevant sections produces more accurate answers than searching complete documents.

Each chunk is stored together with metadata describing its origin, allowing the assistant to cite the original source in its responses.

---

## Document Ingestion

Source documents are collected from official Finnish authorities, primarily the Finnish Food Authority (Ruokavirasto) and Finlex.

The ingestion process consists of:
- Downloading or collecting the source webpages or legislation.
- Translating Finnish documents to English where required while preserving the original meaning.
- Cleaning extracted text by removing unnecessary formatting and preserving headings where appropriate.
- Splitting documents into semantically meaningful chunks.
- Generating embeddings for each chunk.
- Storing the chunks, metadata and embeddings in ChromaDB.
The original language is preserved as metadata so responses can distinguish between original Finnish documents and AI-translated versions.

---

## Document Chunking

The system uses LangChain's `RecursiveCharacterTextSplitter` to divide documents into overlapping chunks before embedding.

Different document types use different chunk sizes to preserve context:

| Document type | Chunk size | Chunk overlap |
|---------------|------------|---------------|
|Finnish legislation (Finlex)| 1800 characters | 300 characters|
Ruokavirasto guidance | 1400 characters | 250 characters |
Other documents | 900 characters | 150 characters|

Using overlapping chunks helps preserve context across chunk boundaries and reduces the chance of important information being split between two retrieved documents.

Each chunk receives a unique chunk identifier before being stored in the vector database.

# 4. Vector Database

The system converts every document chunk into a numerical vector representation using the Hugging Face sentence embedding model:

`all-MiniLM-L6-v2`

The model is loaded locally using Sentence Transformers through the Hugging Face integration.

Purpose:
- Convert document chunks into semantic vector representations.
- Convert user questions into the same embedding space.
- Enable semantic similarity search instead of exact keyword matching.

Embedding dimension: `384`

Using semantic embeddings allows the system to retrieve relevant information even when the user's wording differs from the original documents.

---

# 5. Frameworks and Libraries

The RAG system is implemented using the following libraries.

| Library | Purpose |
|---------|---------|
| LangChain | Tool integration and retrieval pipeline |
| langchain-text-splitters |	RecursiveCharacterTextSplitter for document chunking |
| Sentence Transformers (Hugging Face) | Loading the all-MiniLM-L6-v2 embedding model |
| ChromaDB / langchain-chroma | Persistent vector database and similarity search |

These libraries work together to create, store and retrieve document embeddings used by the assistant.

---

# 6. Vector Database
The processed document embeddings are stored in a persistent ChromaDB vector database.

Database configuration:
```
Collection name:
pet_care_information
```

Persistence directory:
```
resources/chroma_pet_care_db
```

The database is initialised using the LangChain Chroma vector store wrapper together with the embedding model.

Each stored record contains:
- document text
- embedding vector
- metadata
- unique chunk identifier
Persisting the database allows embeddings to be reused across application restarts without rebuilding the entire knowledge base.

---

# 7. Metadata

Each stored document chunk contains metadata describing its source.

Typical metadata fields include:
```json
{
    "title": "...",
    "publisher": "...",
    "topic": "...",
    "source": "...",
    "type": "...",
    "language": "...",
    "original_language": "...",
    "translation": "...",
    "section": "...",
    "section_title": "...",
    "page": ...
}
```

During retrieval the system also assigns a runtime source identifier such as:
```
rag_source_1
rag_source_2
```

These identifiers are used to link retrieved chunks with the sources shown to the user.

---

# 8. Retrieval Workflow

The RAG workflow follows these steps:

```
User Question

        ↓

Question converted into embedding

        ↓

Similarity search in vector database

        ↓

Most relevant document chunks retrieved

        ↓

Retrieved information added to LLM prompt

        ↓

Language model generates answer

        ↓

Response provided to user
```

The number of retrieved chunks is configurable:
- k = 3 for standard questions.
- k = 5 for questions expected to require information from multiple documents (`multi_document=True`).

The retrieval method returns pairs consisting of:
`(document, distance_score)`

The distance score represents the semantic distance between the user's question and the retrieved document chunk. Lower scores indicate greater semantic similarity.

Retrieved chunks are concatenated into a context block that is supplied to the language model together with their associated metadata.

---

9. Reranking
The current implementation does not use a cross-encoder reranker.

Retrieved documents are returned directly from ChromaDB based on vector similarity scores. No additional reranking stage is performed before the retrieved context is provided to the language model.

---

# 10. Answer Generation Strategy

The language model is instructed to:

- Use retrieved documents as the primary source of information.
- Avoid creating unsupported legal requirements.
- Clearly distinguish between legal obligations and recommendations.
- State when information is not available in the knowledge base.
- Prefer official Finnish sources when answering welfare-related questions.

---

# 11. Limitations

The current knowledge base focuses mainly on Finnish pet ownership and welfare requirements.

It can answer questions about:

- Finnish animal welfare legislation
- Identification and registration
- Responsible ownership
- Vaccination guidance

However, it has limited information about:

- Detailed nutrition plans
- Veterinary diagnosis
- Emergency medical situations
- Behaviour training
- Breed recommendations

Future improvements could include adding additional open veterinary and scientific sources covering nutrition, health, and behaviour.