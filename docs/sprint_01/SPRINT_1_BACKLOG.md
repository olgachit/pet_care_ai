# Sprint 1 Backlog – PetCare AI

## 1. Sprint Information

**Project:** PetCare AI

**Sprint:** Sprint 1

**Sprint Duration:** Week 1–3

**Sprint Goal:** Build a working PetCare AI prototype that helps users explore dog and cat breeds, receive basic pet recommendations, and interact with an AI assistant that retrieves relevant information using tools.

## 2. Sprint Objective

The objective of Sprint 1 is to demonstrate that the central concept of PetCare AI works through a small but functional prototype.

The application should allow users to explore dog and cat breeds, access basic pet-care information and ask questions through an AI assistant.

The assistant should use actual tools to retrieve information from external APIs rather than relying entirely on its own generated responses.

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
- Plan the LangChain tools and their responsibilities.
- Define how different language model providers (local Qwen and Groq) will be integrated.
- Document the initial application architecture.

**Acceptance Criteria:**
- The main application components are identified.
- The responsibilities of each component are documented.
- The application structure supports both dogs and cats.
- The architecture supports different language model providers.
- The architecture supports integration between the AI assistant, tools, and external APIs.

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
- Allow users to indicate whether they are interested in a dog, a cat, or either before receiving breed recommendations.
- Compare user answers with available breed characteristics.
- Display suitable options and alternatives.
- Explain why each option may be suitable.

**Acceptance Criteria:**
- Users can indicate that they are considering getting a pet.
- The recommendation process considers whether the user prefers a dog, a cat, or either.
- Both dogs and cats can be considered.
- Recommendations use the user's answers.
- At least one alternative is presented where appropriate.
- Users can select a recommendation to explore more information.
- Recommendations are presented as guidance rather than guaranteed compatibility.

### D. AI Pet-Care Assistant

#### S1-07: Set Up Qwen and LangChain

**User Story:**

As a user, I want to interact with an AI assistant so that I can ask questions about dogs, cats, breeds, and pet care using natural language.

**Tasks:**
- Configure the local Qwen model.
- Configure access to a Groq-hosted language model.
- Set up LangChain.
- Implement the assistant interaction.
- Implement a model-provider selection mechanism.
- Configure conversation history if needed.
- Handle model errors and API failures.

**Acceptance Criteria:**
- Users can send messages to the assistant.
- Both Qwen and Groq can generate understandable responses.
- The application can switch between the configured model providers.
- Both models can use the same application tools.
- Model errors and API failures are handled appropriately.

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
   - Clearly communicates that the estimate is general information, not veterinary or nutritional advice.

**Tasks:**
- Implement the breed search tool.
- Implement the breed details tool.
- Implement the diet calculation tool.
- Register tools with the LangChain agent.
- Test actual tool calling through local Qwen.
- Test actual tool calling through the Groq-hosted model.
- Verify that both models use the same tool definitions and expected input/output structures.

**Acceptance Criteria:**
- Both models can call the appropriate tools.
- Breed information is retrieved from the external APIs.
- Tool arguments are validated and handled appropriately.
- The assistant explains retrieved information in natural language.
- The assistant does not invent unavailable information.
- Tool errors and missing data are handled appropriately.
- Tool-calling results can be compared between the two models.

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

### E. User Interface

#### S1-10: Develop the Streamlit Interface

**User Story:**

As a user, I want a simple and accessible interface so that I can explore breeds,recieve pet recommendations and interact with the AI assistant without using the command line.

**Tasks:**
- Create the main Streamlit application.
- Create navigation for the main features.
- Connect the interface to the backend functionality.
- Display retrieved breed information and available images.
- Display AI assistant responses clearly.

**Acceptance Criteria:**
- Users can navigate between the main features.
- Users can explore dog and cat breeds.
- Users can receive basic pet recommendations.
- Users can interact with the AI assistant.
- The interface displays retrieved information clearly.
- The main workflow works without manually executing individual Python functions.

### F. Testing and Documentation

#### S1-11: Test the Sprint 1 Prototype

**User Story:**

As a development team member, I want to test the main application features so that we can verify the prototype works for both prospective and existing pet owners.

**A. Functional Test Scenarios:**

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
- User shares information about their pet during the current conversation.
- User asks a follow-up question.
- Assistant uses the available conversation context to provide a relevant response.
- Assistant does not rely on previously saved pet profiles.

**B. Model Evaluation: Local Qwen vs Groq**
- Use the same test cases and tool definitions for both models.
- Evaluate tool selection and argument correctness.
- Evaluate successful tool execution.
- Check whether generated answers are consistent with retrieved information.
- Compare response quality and instruction-following.
- Measure response time and successful completion rate.
- Record errors, limitations, and cases requiring human review.

**C. End-to-End Testing**
- Test the complete workflow from user input to the final assistant response.
- Verify integration between the Streamlit interface, AI assistant, LangChain tools, and external APIs.
- Test missing information and API or model failures.
- Verify that the application provides understandable responses when errors occur.

**Acceptance Criteria:**
- All main application features are tested.
- Both dog and cat functionality are evaluated.
- Both models are tested using the same representative scenarios and tools.
- Actual tool calls, arguments, and returned results are recorded.
- Model responses are checked against retrieved information.
- Response times and evaluation results are documented.
- Important errors, limitations, and cases requiring human review are recorded.
- End-to-end workflows are tested successfully.
- Test results are available for the Sprint 1 demonstration and evaluation.

#### S1-12: Update Project Documentation

**User Story:**

As a development team member, I want clear and up-to-date project documentation so that users and developers can understand, set up, and work with the application.

**Tasks:**
- Update the README with the current project features and scope.
- Document the application setup and installation instructions.
- Document the external APIs and their integration.
- Document the LangChain tools and their responsibilities.
- Document the AI model configuration for local Qwen and Groq.
- Record the model evaluation methodology and results.
- Document known limitations and possible future improvements.

**Acceptance Criteria:**
- The README reflects the implemented Sprint 1 features.
- Setup instructions allow another developer to run the application.
- External API integrations and AI tools are documented.
- Instructions for configuring the required model access are available.
- Qwen and Groq evaluation results are recorded.
- Known limitations and future improvements are documented.
- Documentation does not describe unimplemented features as completed.

## 4. Sprint 1 Demo Goal

Demonstrate a working PetCare AI prototype that allows users to explore dog and cat breeds, receive basic pet recommendations, and ask pet-care questions through a Streamlit interface.

The demo should show:
- Dog and cat breed information retrieved from external APIs.
- Basic pet recommendations based on user lifestyle and preferences.
- An AI assistant that uses LangChain tools to retrieve information and answer questions.
- Basic dog and cat care checklists.
- Successful integration with both local Qwen and a Groq-hosted language model.
- A comparison of Qwen and Groq using the same test scenarios and tools, supported by recorded outputs and evaluation results.

The demonstration should show actual integration between the user interface, external APIs, language models, and LangChain tools.

## 5. Definition of Done

A Sprint 1 backlog item is considered complete when:

- The implementation meets its acceptance criteria.
- The feature works as expected in the application.
- Relevant tests have been completed successfully.
- Errors and missing data are handled appropriately.
- The implementation is integrated into the project.
- Relevant documentation is updated.
- The team has reviewed and accepted the completed work.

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

Sprint 1 is considered successful when:

- Users can explore dog and cat breeds through the application.
- Breed information and available images are retrieved from the respective external APIs.
- Users can receive basic pet recommendations based on their lifestyle and preferences.
- The AI assistant can answer general pet-related questions using LangChain tools.
- The assistant can retrieve breed information through the appropriate tools.
- Basic care checklists for dogs and cats are available.
- The Streamlit interface supports the main application workflows.
- Both local Qwen and the Groq-hosted model can interact with the same tools.
- Both models are evaluated using the same test scenarios.
- Model evaluation results, including tool-calling performance, response quality, and execution time, are recorded.
- Main application workflows and error-handling scenarios are tested.
- Project documentation is updated to reflect the implemented features and evaluation results.

The main priority is demonstrating a functional end-to-end prototype rather than implementing every planned feature in full.
