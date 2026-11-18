
# Product Vision — PetCare AI

## 1. Product Overview

PetCare AI is an AI-powered pet companion designed to help people make informed decisions about pet ownership and access practical guidance for everyday pet care.

The application combines a conversational AI assistant, external pet-information APIs, structured data, and integrated tools to make pet-care information more accessible and understandable.

PetCare AI focuses on dogs and cats and serves both prospective and existing pet owners.

Users can explore breeds and ask general pet-care questions without creating an account. Registered users can also manage pet profiles and access saved information and conversation history.

The application was developed incrementally:

- **Sprint 1:** Established the AI assistant, breed information retrieval, basic recommendations, and Streamlit interface.
- **Sprint 2:** Extended the application with MCP integration, authentication, pet profiles, additional pet-care features, data optimization, and automated testing.

The long-term vision is to develop a reliable and personalized AI-powered pet-care platform that supports responsible pet ownership.

## 2. Problem Statement

Choosing and caring for a pet requires understanding breed characteristics, living requirements, nutritional needs, and everyday care responsibilities.

Prospective pet owners may struggle to identify suitable pets based on their lifestyle and living conditions. They may also find it difficult to compare information from different sources.

Existing pet owners often need practical information about their pets but must search across multiple websites to find relevant guidance.

PetCare AI addresses these challenges by providing a centralized application where users can explore breeds, receive recommendations, manage pet information, and access AI-assisted pet-care guidance.

The application aims to make reliable information easier to access while promoting responsible pet ownership.

## 3. Target Users

PetCare AI serves two main user groups.

### 3.1 Prospective Pet Owners

People considering getting a dog or cat who want to make informed decisions before adopting or purchasing a pet.

Their needs include:

- Exploring and comparing dog and cat breeds.
- Understanding breed characteristics and care requirements.
- Receiving recommendations based on lifestyle and preferences.
- Identifying suitable alternatives.
- Preparing for the responsibilities of pet ownership.

### 3.2 Existing Pet Owners

People who already own a dog or cat and want practical guidance for everyday pet care.

Their needs include:

- Creating and managing pet profiles.
- Saving relevant information about their pets.
- Accessing previous conversations.
- Asking questions about pet care and nutrition.
- Finding trusted information about animal welfare and care requirements.

## 4. Proposed Solution

PetCare AI provides a conversational AI assistant supported by external APIs, application services, a database, and integrated tools.

Users can explore pet breeds, receive recommendations, generate basic care checklists, and ask questions about pet-care topics.

The application retrieves breed information through Dog API and TheCatAPI and presents available characteristics in a consistent format.

The assistant uses tools to retrieve relevant information rather than relying only on generated responses.

Sprint 2 introduced the Model Context Protocol (MCP), allowing the AI assistant to access selected application tools through a reusable MCP server and client.

The application also supports user authentication, saved pet profiles, persistent conversation history, and additional pet-care functionality.

The solution aims to provide useful, understandable information while encouraging responsible decisions about animal ownership and welfare.

## 5. Core Features

### 5.1 Discover and Choose a Pet

- Explore dog and cat breeds.
- Search breeds using relevant characteristics.
- Provide lifestyle-based recommendations.
- Explain why particular breeds may be suitable.
- Present alternatives where appropriate.
- Communicate limitations in available breed data.

### 5.2 Breed Information

- Retrieve breed information through external APIs.
- Display available characteristics and breed images.
- Provide information about size, energy, shedding, and temperament.
- Support breed-specific questions through the AI assistant.
- Improve retrieval efficiency using caching and background preloading.

### 5.3 AI Pet-Care Assistant

- Answer general dog and cat care questions.
- Retrieve relevant information using integrated tools.
- Support breed search and detailed breed information retrieval.
- Generate basic pet-care and adoption-preparation checklists.
- Search approved external pet-care resources.
- Provide explanations based on available tool results.
- Handle missing information and tool failures appropriately.

### 5.4 User Accounts and Pet Profiles

- Support user registration and authentication.
- Maintain persistent login sessions.
- Allow registered users to create and manage pet profiles.
- Store relevant pet characteristics and preferences.
- Support guest and registered-user conversations.
- Maintain conversation and message history.

### 5.5 Nutrition and Care Guidance

- Provide basic dog and cat care checklists.
- Calculate estimated calorie and food portions using available inputs.
- Present general information about everyday pet-care responsibilities.
- Explain the limitations of general nutritional guidance.
- Encourage consultation with veterinary professionals when appropriate.

### 5.6 MCP-Enabled Tools

PetCare AI includes a project-owned MCP server and client.

The MCP server exposes three application tools:

| MCP Tool | Purpose |
|---|---|
| `search_pets_mcp` | Search dog and cat breeds using available filters |
| `get_breed_info_mcp` | Retrieve detailed breed information |
| `search_pet_care_resources_mcp` | Search approved external pet-care resources |

The MCP client connects the assistant to the server using the Model Context Protocol.

The existing care-plan tool remains available as a local application tool.

This architecture allows selected capabilities to be reused by other MCP-compatible clients.

## 6. Technology and Architecture

PetCare AI uses the following technologies:

| Technology | Purpose |
|---|---|
| Python | Main application development |
| Streamlit | User interface |
| Qwen | Language models for AI-assisted interaction |
| Groq | Hosted Qwen inference and tool calling |
| Google Colab | Local Qwen model evaluation |
| LangChain | Tool integration and application orchestration |
| MCP Python SDK | MCP server implementation |
| LangChain MCPAdapter | MCP client integration |
| SQLite | Persistent application data |
| Dog API | Dog breed information |
| TheCatAPI | Cat breed information and images |
| Tavily | External pet-care resource search |
| Pytest / unittest | Automated testing |

### 6.1 AI Model Configurations

The project evaluates two model configurations:

- **Groq-hosted Qwen 3.8-27B:** Supports the integrated MCP-enabled assistant workflow.
- **Local Qwen 3.5-4B:** Evaluated in Google Colab using 4-bit quantization.

Both configurations are evaluated using representative pet-care scenarios.

The comparison examines tool selection, argument correctness, response grounding, execution time, and error handling.

### 6.2 Application Architecture

The main integrated workflow is:

User → Streamlit → AI Assistant → MCP Client → MCP Server → Application Tools / External APIs → Tool Result → Assistant Response

The application also uses local tools and SQLite database services for relevant functionality.

The MCP server exposes selected reusable tools while existing application services retain their responsibilities.

### 6.3 Data Management

SQLite stores application information across seven main entities:

- Users
- Authentication sessions
- Pet profiles
- Recommendation profiles
- Conversations
- Messages
- Tool execution logs

Breed information continues to be retrieved from external APIs rather than maintained as the primary local database.

## 7. Animal Welfare, Privacy, and Responsible AI

PetCare AI aims to provide helpful and responsible information about pet ownership and animal care.

The system should:

- Present breed recommendations as guidance rather than guaranteed compatibility.
- Avoid inventing missing information.
- Verify AI-generated claims against retrieved tool results where possible.
- Use reliable pet-care and animal-welfare information sources.
- Clearly communicate uncertainty and unavailable information.
- Avoid presenting AI responses as veterinary diagnoses or professional medical advice.
- Encourage consultation with qualified veterinary professionals for health concerns.
- Protect user information through appropriate authentication and data-access controls.
- Store API credentials securely outside the source code.
- Handle tool failures and external-service errors transparently.

Evaluation findings are used to identify limitations and prioritize improvements in response grounding, tool selection, and error handling.

## 8. Future Product Development

The long-term vision is to make PetCare AI more reliable, personalized, and capable of supporting additional pet-care needs.

Potential future improvements include:

### 8.1 Retrieval-Augmented Generation (RAG)

Introduce a structured knowledge base and retrieval workflow to improve the grounding and traceability of pet-care information.

### 8.2 Model Fine-Tuning

Explore fine-tuning language models for selected pet-care tasks and evaluate whether the resulting models improve performance over the existing configurations.

### 8.3 Image Classification

Explore image classification to support additional pet-related interactions.

This feature was initially considered for Sprint 2 but was deferred to Sprint 3 due to reduced development capacity.

### 8.4 Personalization

Expand the use of saved pet profiles to provide more relevant guidance based on individual pet characteristics and user preferences.

### 8.5 Reliability and Evaluation

Continue improving:

- Tool selection and validation.
- Response grounding and source verification.
- MCP error reporting.
- Automated testing and regression evaluation.
- Application performance and maintainability.

These future improvements will be prioritized through the Product Backlog and subsequent Sprint Planning.

## 9. Product Success Criteria

PetCare AI is considered successful when it can:

- Help users explore and compare dog and cat breeds.
- Provide useful breed recommendations based on user preferences.
- Retrieve relevant information through external APIs and application tools.
- Support general pet-care questions through the AI assistant.
- Allow registered users to manage pet information.
- Preserve conversation history and relevant application data.
- Integrate MCP-enabled tools into useful user workflows.
- Provide a functional and understandable Streamlit interface.
- Handle invalid inputs and unavailable information appropriately.
- Demonstrate functionality through testing and evaluation.
- Communicate limitations and promote responsible pet ownership.

Success is evaluated through working application demonstrations, automated tests, and assistant-level evaluation rather than implementation claims alone.

## 10. Related Documentation

### Product and Scrum

- [Product Backlog](PRODUCT_BACKLOG.md)
- [Sprint 1 Backlog](sprint_01/SPRINT_1_BACKLOG.md)
- [Sprint 2 Backlog](sprint_02/SPRINT_2_BACKLOG.md)
- [Sprint 2 Review and Retrospective](sprint_02/SPRINT_2_REVIEW_and_RETROSPECTIVE.md)

### Architecture and Implementation

- [Architecture](ARCHITECTURE.md)
- [MCP Integration](MCP_INTEGRATION.md)
- [Database Documentation](DATABASE_DOCUMENTATION.md)
- [Authentication Documentation](AUTHENTICATION_DOCUMENTATION.md)
- [Caching Documentation](CACHING_DOCUMENTATION.md)
- [Data Pipeline and Design Patterns](DATA_PIPELINE_AND_DESIGN_PATTERNS.md)
- [API Documentation](API_DOCUMENTATION.md)
- [Setup Guide](SETUP.md)

### Testing and Evaluation

- [Sprint 1 Model Evaluation](sprint_01/MODEL_EVALUATION.md)
- [Sprint 2 Evaluation](sprint_02/SPRINT_2_EVALUATION.md)
- [Sprint 2 Unit Testing](sprint_02/SPRINT_2_UNIT_TESTING.md)
- [Database Testing](DATABASE_TESTING.md)
