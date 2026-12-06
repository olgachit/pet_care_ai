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

Each chunk is stored together with metadata describing its origin.

Example metadata:

```json
{
        "source_id": "rag_source_1",
        "title": "Dogs, Cats and Ferrets – Identification and Registration",
        "publisher": "Finnish Food Authority (Ruokavirasto)",
        "topic": "animal_identification_and_registration",
        "url": "https://www.ruokavirasto.fi/en/animals/animal-keeping-identification-and-registration/animal-identification/dogs-cats-and-ferrets/",
        "type": "webpage",
        "language": "English",
        "distance": 0.5688388347625732
}
```

---

# 4. Vector Database

The processed documents are stored in a vector database using ChromaDB.

The purpose of the vector database is to store numerical representations of document chunks and allow semantic similarity search.

Each text chunk is converted into an embedding vector using an embedding model.

Instead of searching only for exact keywords, the system searches for similar meanings.

Example:

User question:

"Who is responsible for taking care of my dog?"

The system can retrieve documents related to:

- owner responsibilities
- animal care requirements
- welfare obligations

even if the exact words "responsible" or "taking care" are not present.

The vector database stores:

- Document embeddings
- Original text chunks
- Source information
- Metadata

---

# 5. Retrieval Workflow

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

Example:

User question:

"Do I need to register my cat in Finland?"

Retrieval process:

1. The question is converted into a vector representation.
2. The vector database searches for similar content.
3. Relevant chunks from Ruokavirasto identification guidance are retrieved.
4. The retrieved information is provided to the language model.
5. The assistant generates an answer based on the official source.

---

# 6. Answer Generation Strategy

The language model is instructed to:

- Use retrieved documents as the primary source of information.
- Avoid creating unsupported legal requirements.
- Clearly distinguish between legal obligations and recommendations.
- State when information is not available in the knowledge base.
- Prefer official Finnish sources when answering welfare-related questions.

---

# 7. Limitations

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