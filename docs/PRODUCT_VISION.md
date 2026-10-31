# Product Vision – PetCare AI

## 1. Product Overview

PetCare AI is an AI-powered pet companion that helps people make informed decisions about pet ownership and provides guidance for everyday pet care.

The application combines an AI assistant, external pet-information APIs, and structured information to make pet ownership easier to understand.

PetCare AI initially focuses on dogs and cats, with the possibility of supporting additional animal species in future versions.

Users can explore pet information and interact with the AI assistant without creating an account or a pet profile.

## 2. Problem Statement

Choosing and caring for a pet involves understanding different breeds, their characteristics, living requirements, nutritional needs, and general care responsibilities.

People considering getting a pet may struggle to identify which animal is suitable for their lifestyle and circumstances. They may also find it difficult to access reliable and understandable information about different breeds.

Existing pet owners may have questions about their pets' everyday needs but have to search through multiple websites and sources to find relevant information.

PetCare AI aims to address these challenges by providing a centralised platform where users can explore pets, access breed information, receive recommendations, and get AI-assisted guidance about everyday pet care.

## 3. Target Users

PetCare AI serves two main groups of users.

### 3.1 Prospective Pet Owners

People who are considering getting a dog or cat and want to understand their options before making a decision.

Their needs include:

- Exploring different dog and cat breeds.
- Understanding breed characteristics and care requirements.
- Receiving recommendations based on their lifestyle and preferences.
- Comparing suitable alternatives.
- Learning about the responsibilities of owning a pet.

### 3.2 Existing Pet Owners

People who already own a dog or cat and want help understanding their pets' everyday needs.

Their needs include:

- Accessing information about different breeds.
- Receiving general guidance about everyday pet care.
- Asking questions about their pets and their care requirements.
- Finding relevant information without searching multiple sources.

## 4. Proposed Solution

PetCare AI provides an AI-powered assistant supported by external pet-information APIs and structured care information.

Users can explore dog and cat breeds, receive basic pet recommendations, and ask questions about everyday pet care.

The AI assistant uses tools to retrieve relevant information from external APIs and uses information shared during the current conversation to provide more relevant responses.

The system aims to make pet information more accessible while helping users understand the responsibilities involved in pet ownership.

## 5. Core Features

### 5.1 Discover and Choose a Pet

- Allow prospective owners to explore dogs and cats.
- Ask questions about lifestyle and preferences.
- Recommend suitable options based on user answers.
- Explain why particular options may be suitable.
- Present alternatives where appropriate.

### 5.2 Breed Information

- Search for dog and cat breeds.
- Retrieve breed information through external APIs.
- Display available characteristics and care information.
- Display breed images when available.
- Allow users to ask follow-up questions through the AI assistant.

### 5.3 AI Pet-Care Assistant

- Answer general dog and cat care questions.
- Retrieve breed information through external API tools.
- Explain retrieved information in natural language.
- Use information shared during the current conversation to make responses more relevant.
- Ask follow-up questions when necessary information is missing.
- Avoid inventing information that cannot be verified.

### 5.4 Basic Pet-Care Checklists

- Provide basic care checklists for dogs and cats.
- Present practical information about everyday responsibilities.
- Help prospective owners understand what they need to prepare.

## 6. Technology and Architecture

The project will use the following technologies:

| Technology | Purpose |
|---|---|
| Python | Main application development |
| Streamlit | User interface |
| Qwen | Local language model for the AI assistant |
| Groq | Hosted language model for comparison and evaluation |
| LangChain | AI orchestration and tool integration |
| Dog API v2 | Retrieving dog breed information |
| TheCatAPI | Retrieving cat breed information and images |

The application will use separate API integrations for dogs and cats while maintaining a consistent internal structure for retrieving and presenting pet information.

The model integration should support different language model providers, allowing local Qwen and a Groq-hosted model to use the same tools and evaluation tasks.

The project will compare the models based on tool-calling performance, response quality, reliability, and execution time.

MCP (Model Context Protocol) is planned for Sprint 2 as part of the project's further development.

## 7. Animal Welfare and Responsible AI

PetCare AI should provide helpful and responsible information about pet ownership and animal care.

The system should:

- Present recommendations as guidance rather than guarantees of compatibility.
- Avoid inventing missing pet information.
- Distinguish retrieved information from AI-generated explanations.
- Use reliable information sources where possible.
- Avoid presenting AI responses as veterinary diagnoses or professional medical advice.
- Encourage users to consult veterinary professionals when dealing with health concerns.
