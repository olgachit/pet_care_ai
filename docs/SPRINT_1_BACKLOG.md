# Sprint 1 Backlog – PetCare AI

## 1. Sprint Information

**Project:** PetCare AI

**Sprint:** Sprint 1

**Sprint Duration:** Week 1–3

**Sprint Goal:** Build a working PetCare AI prototype that helps users explore dog and cat breeds, receive basic pet recommendations, and interact with an AI assistant that retrieves relevant information using tools.

## 2. Sprint Objective

The objective of Sprint 1 is to demonstrate that the central concept of PetCare AI works through a small but functional prototype.

The application should allow users to explore dog and cat breeds, access basic pet-care information and ask questions through an AI assistant.

The assistant should use actual tools to retrieve information from external APIs and the SQLite database rather than relying entirely on its own generated responses.

The focus is on implementing the main workflow rather than building the complete product.

## 3. Sprint Backlog Items

### A. Project Setup and Architecture

#### S1-01: Set Up the Development Environment

**User Story:**

As a development team member, I want a shared and organised development environment so that all team members can contribute to the project consistently.

**Tasks:**
- Create the GitHub repository.
- Set up the Python project structure.
- Create and configure a virtual environment.
- Install the required dependencies.
- Create a requirements.txt file.
- Configure environment variables using a .env file.
- Create a .env.example file without actual API keys.

**Acceptance Criteria:**
- All team members can access the repository.
- The application can be run locally.
- Dependencies are documented.
- API keys and other secrets are not committed to GitHub.

#### S1-02: Design the Initial Application Architecture

**User Story:**

As a development team member, I want a clear application structure so that the interface, database, AI assistant, and external APIs can work together.

**Tasks:**
- Define the main application components.
- Decide how dog and cat API integrations will be organised.
- Define the SQLite database structure.
- Plan the LangChain tools.
- Document the initial architecture.

**Acceptance Criteria:**
- The main application components are identified.
- The responsibilities of each component are documented.
- The application structure supports both dogs and cats.

### B. Breed Information and External APIs

#### S1-03: Integrate Dog API v2

**User Story:**

As a user, I want to explore dog breeds so that I can learn about their characteristics and care requirements.

**Tasks:**
- Investigate Dog API v2 documentation.
- Configure API access.
- Retrieve available dog breed information.
- Retrieve breed images where available.
- Extract relevant breed characteristics.
- Handle API errors and missing information.

**Acceptance Criteria:**
- The application can retrieve dog breed information.
- Available breed characteristics can be displayed.
- Breed images are displayed when available.
- API failures are handled appropriately.

#### S1-04: Integrate TheCatAPI

**User Story:**

As a user, I want to explore cat breeds so that I can learn about their characteristics and care requirements.

**Tasks:**
- Investigate TheCatAPI documentation.
- Configure API access.
- Retrieve available cat breed information.
- Retrieve breed images where available.
- Extract relevant breed characteristics.
- Handle API errors and missing information.

**Acceptance Criteria:**
- The application can retrieve cat breed information.
- Available breed characteristics can be displayed.
- Breed images are displayed when available.
- API failures are handled appropriately.

#### S1-05: Implement Breed Search and Information Display

**User Story:**

As a user, I want to search for a dog or cat breed and view its information so that I can learn about different animals without creating an account or pet profile.

**Tasks:**
- Create a common structure for breed information.
- Implement breed search functionality.
- Allow users to select dogs or cats.
- Display available breed information.
- Display breed images where available.
- Display relevant characteristics and care requirements.

**Acceptance Criteria:**
- Users can search for both dog and cat breeds.
- Breed information is retrieved from the appropriate API.
- Users can view available characteristics and care information.
- Users can explore breeds without creating a pet profile.

### C. Pet Recommendations

#### S1-06: Implement Basic Pet Recommendations

**User Story:**

As a prospective pet owner, I want to receive basic dog and cat recommendations based on my lifestyle and preferences so that I can explore which pets might be suitable for me.

**Tasks:**
- Identify relevant lifestyle questions.
- Collect user preferences through the application.
- Implement basic recommendation logic.
- Compare user answers with available breed characteristics.
- Display suitable options and alternatives.
- Explain why each option may be suitable.

**Acceptance Criteria:**
- Users can indicate that they are considering getting a pet.
- Both dogs and cats can be considered.
- Recommendations use the user's answers.
- At least one alternative is presented where appropriate.
- Users can select a recommendation to explore more information.
- Recommendations are presented as guidance rather than guaranteed compatibility.

### E. AI Pet-Care Assistant

#### S1-07: Set Up Qwen and LangChain

**User Story:**

As a user, I want to interact with an AI assistant so that I can ask questions about dogs, cats, breeds, and pet care using natural language.

**Tasks:**
- Configure access to Qwen.
- Set up LangChain.
- Implement the assistant interaction.
- Configure conversation history if needed.
- Handle model errors and API failures.

**Acceptance Criteria:**
- Users can send messages to the assistant.
- The assistant can generate understandable responses.
- Model errors are handled appropriately.

#### S1-08: Implement AI Tools for Information Retrieval

**User Story:**

As a user, I want the AI assistant to retrieve actual pet information using tools so that its answers are based on available data.

**Planned Tools:**

1. `search_breeds_tool`
   - Retrieves dog or cat breed information from the appropriate external API.

2. `get_breed_details_tool`
   - Retrieves additional information about a selected breed.

3. `estimate_diet_tool`
   - Estimates daily energy needs using an appropriate documented formula



**Tasks:**
- Implement the breed search tool.
- Implement the breed details tool.
- Implement the diet calculation tool.
- Register tools with the LangChain agent.
- Test actual tool calling through Qwen.

**Acceptance Criteria:**
- The assistant can call the appropriate tools.
- Breed information is retrieved from the external APIs.
- The assistant explains retrieved information in natural language.
- The assistant does not invent unavailable information.

#### S1-09: Implement Basic Dog and Cat Care Checklists

**User Story:**

As a pet owner or prospective pet owner, I want to access basic care checklists so that I understand the everyday responsibilities of caring for a dog or cat.

**Tasks:**
- Identify basic dog-care requirements.
- Identify basic cat-care requirements.
- Organise the information into checklists.
- Display relevant information in the application.
- Make the information accessible to the AI assistant where appropriate.

**Acceptance Criteria:**
- Basic checklists are available for both dogs and cats.
- Information covers relevant everyday care responsibilities.
- Users can access the checklists without creating a profile.
- The assistant can explain checklist items.

### F. User Interface

#### S1-10: Develop the Streamlit Interface

**User Story:**

As a user, I want a simple and accessible interface so that I can explore breeds, manage pet profiles, and interact with the AI assistant without using the command line.

**Tasks:**
- Create the main Streamlit application.
- Create navigation for the main features.
- Connect the interface to the backend functionality.

**Acceptance Criteria:**
- Users can navigate between the main features.
- Users can explore dog and cat breeds.
- Users can interact with the AI assistant.
- The interface displays retrieved information clearly.
- The main workflow works without manually executing individual Python functions.

### G. Testing and Documentation

#### S1-11: Test the Sprint 1 Prototype

**User Story:**

As a development team member, I want to test the main application features so that we can verify the prototype works for both prospective and existing pet owners.

**Test Scenarios:**

**TC-01: Dog Breed Exploration**
- User selects dogs.
- Searches for a breed.
- System retrieves breed information.
- Breed characteristics and an available image are displayed.

**TC-02: Cat Breed Exploration**
- User selects cats.
- Searches for a breed.
- System retrieves breed information.
- Breed characteristics and an available image are displayed.

**TC-03: Pet Recommendation**
- User provides lifestyle and preference information.
- System recommends suitable options.
- System explains its recommendations and provides alternatives where appropriate.

**TC-04: AI Breed Information Retrieval**
- User asks the assistant about a breed.
- Assistant calls the appropriate API tool.
- Assistant explains the retrieved information.

**TC-05: AI Personalised Pet-Care Question**
- User asks a question about an existing pet.
- Assistant retrieves the relevant profile from SQLite.
- Assistant uses the available profile information to personalise its response.

**Acceptance Criteria:**
- All main features are tested.
- Test inputs and actual results are documented.
- Important errors and limitations are recorded.
- Both dog and cat functionality are evaluated.

#### S1-12: Update Project Documentation

**User Story:**

As a development team member, I want the project documentation to describe the application and its setup so that other team members can understand, run, and contribute to the project.

**Tasks:**
- Update README.md.
- Document installation and setup instructions.
- Document external API integrations.
- Document AI tools and their responsibilities.
- Record Sprint 1 results and limitations.

**Acceptance Criteria:**
- The README includes setup instructions.
- Main features and technologies are documented.
- External APIs and database usage are described.
- Sprint 1 progress and known limitations are recorded.

## 4. Sprint 1 Demo Goal

At the end of Sprint 1, the team should demonstrate the following workflow:

1. A user opens the PetCare AI application.
2. The user searches for and explores breed information.
3. The application retrieves breed details and an image where available.
5. The user asks the AI assistant a question about a breed or their pet.
6. The assistant calls the appropriate tool to retrieve information.
7. The assistant explains the retrieved information in natural language.

The demonstration should show actual integration between the user interface, external APIs, SQLite database, Qwen, and LangChain tools.

## 5. Definition of Done

A Sprint 1 backlog item is considered complete when:

- Its acceptance criteria are satisfied.
- The implementation has been tested.
- It works with the other relevant application components.
- Errors and missing information are handled appropriately.
- Code has been committed and pushed to GitHub.
- Relevant documentation has been updated.

The Sprint 1 prototype is considered complete when the main demonstration workflow can be executed successfully and its results have been documented.

## 6. Sprint 1 Scope and Limitations

Sprint 1 focuses on the minimum functionality required to demonstrate the PetCare AI concept.

The following features are outside the initial Sprint 1 scope unless time allows:

- Support for additional animal species.
- Advanced personalised care plans.
- Advanced nutrition and calorie calculators.
- Veterinary diagnosis or medical recommendations.
- Full RAG knowledge base.
- Advanced MCP integrations.
- Complex user authentication and multi-user account management.

These features can be considered for future sprints.

## 7. Sprint 1 Success Criteria

Sprint 1 is successful when:

- Users can explore both dog and cat breeds.
- External APIs provide breed information.
- Users can access basic dog and cat care checklists.
- Qwen can interact with LangChain tools to retrieve relevant information.
- The Streamlit interface supports the main application workflow.
- Representative test scenarios have been executed and documented.

The main priority is demonstrating a functional end-to-end prototype rather than implementing every planned feature in full.