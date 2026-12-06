# A2A and Deep Agents Architecture

## 1. Overview

PetCare AI uses a multi-agent architecture that combines **Deep Agents** and the **Agent2Agent (A2A) protocol** to handle different types of pet-related requests.

The architecture separates responsibilities between a central AI Concierge and four specialised agents. Each specialist focuses on a particular domain and can execute tasks using its own logic and tools.

The main components are:

- **Deep Agents Concierge** – the central agent responsible for understanding user requests, coordinating specialist agents, and generating the final response.
- **Reviewer subagent** – an internal subagent used by the Concierge to review the gathered information and provide feedback before the final response.
- **A2A specialist agents** – independent agents responsible for specific pet-related domains.
- **Shared A2A infrastructure** – reusable components for communication between the Concierge and specialist agents.
- **MCP integration** – provides access to existing shared pet-related tools and resources.

The purpose of this architecture is to separate responsibilities, improve maintainability, and allow individual specialists to be developed and tested independently.

---

## 2. A2A Specialist Agents

PetCare AI currently uses four specialised A2A agents.

| Specialist | Port | Responsibility |
|---|---:|---|
| Breed & Adoption | 8001 | Breed information, breed suitability, and adoption-related guidance |
| Health & Care | 8002 | Pet health, everyday care, animal welfare, and care-related resources |
| Pet Budget | 8003 | Pet ownership cost estimation and budget calculations |
| Pet Travel & Regulations | 8004 | Pet travel requirements, regulations, and jurisdiction-specific information |

Each specialist runs as an independent A2A server.

This separation allows each agent to handle its own domain without requiring the Concierge to contain all specialist logic.

### 2.1 Breed & Adoption Specialist

The Breed & Adoption Specialist handles questions about dog and cat breeds, breed characteristics, and adoption suitability.

Its responsibilities include:

- Searching for suitable breeds based on user preferences.
- Retrieving detailed breed information.
- Considering factors such as size, energy level, temperament, and shedding.
- Helping users understand which breeds may fit their lifestyle.

The specialist can use pet-related MCP tools, including:

- `search_pets_mcp`
- `get_breed_info_mcp`

### 2.2 Health & Care Specialist

The Health & Care Specialist handles pet health, everyday care, and animal welfare questions.

Its responsibilities include:

- Finding relevant pet care information.
- Retrieving information from trusted sources.
- Supporting animal welfare-related questions.
- Finding jurisdiction-specific legal and welfare information when relevant.

It can access the shared pet care resource functionality through MCP, including:

- `search_pet_care_resources_mcp`

For legal and welfare information, the resource service applies jurisdiction-specific approved domains. For example:

- Finland: `ruokavirasto.fi`
- Sweden: `jordbruksverket.se`

This helps ensure that legal and welfare information is retrieved from relevant official sources.

### 2.3 Pet Budget Specialist

The Pet Budget Specialist handles pet ownership cost calculations.

Its responsibilities include:

- Calculating estimated monthly expenses.
- Calculating annual ownership costs.
- Organising expenses into cost categories.
- Returning structured budget results.

Example cost categories include:

- Food
- Supplies
- Insurance
- Veterinary care
- Grooming
- Other annual expenses

The specialist returns structured calculation results that the Concierge can use when preparing the final response.

### 2.4 Pet Travel & Regulations Specialist

The Pet Travel & Regulations Specialist handles questions about travelling with pets and understanding applicable regulations.

Its responsibilities include:

- Searching for pet travel requirements.
- Retrieving official regulatory information.
- Considering the departure and destination jurisdictions.
- Finding information about identification, vaccination, documentation, and other travel requirements.

The specialist uses the shared pet care resource functionality to retrieve relevant information.

For example, when a user asks about travelling from Finland to Sweden with a dog, the specialist can retrieve information relevant to both jurisdictions.

The resource service applies the appropriate approved domains when searching for jurisdiction-specific legal and welfare information.

---

## 3. Shared A2A Infrastructure

To avoid duplicating communication logic across the specialist agents, PetCare AI uses shared A2A infrastructure.

The shared components provide reusable functionality for creating and managing A2A servers and clients.

The main goals are:

- Reduce duplicated code.
- Keep server and client configuration consistent.
- Standardise communication between agents.
- Make it easier to add additional specialist agents.
- Simplify maintenance and testing.

Each specialist retains its own domain-specific logic while using common infrastructure for communication.

### 3.1 Independent Specialist Servers

Each specialist runs on its own port:

- Breed & Adoption: `8001`
- Health & Care: `8002`
- Pet Budget: `8003`
- Pet Travel & Regulations: `8004`

The Streamlit application runs separately on port `8501`.

The independent server structure allows specialists to be started, stopped, and tested individually.

### 3.2 A2A Communication

The Concierge communicates with specialist agents through A2A rather than directly calling their internal Python functions. PetCare AI uses **A2A protocol version 1.0 with the JSON-RPC 2.0 binding** for communication between the Concierge and its specialist agents. This allows the agents to exchange structured requests and responses through a standardised communication protocol.

Each specialist publishes an Agent Card describing its identity, capabilities, skills, and communication endpoint. The Concierge's A2A client retrieves and validates this card before establishing communication.

At a high level, the communication process is:

1. The Concierge identifies which specialist is appropriate for the request.
2. The A2A client communicates with the selected specialist server.
3. The specialist receives the task.
4. The specialist executes its domain-specific logic.
5. The specialist returns its result.
6. The Concierge uses the returned information to continue processing the request.

A2A task states provide information about the progress and completion of specialist tasks.

For example, a successfully completed task can return:

`TASK_STATE_COMPLETED`

This allows the application to distinguish between successful task execution and communication or execution failures.

### 3.3 A2A Security and Communication Controls

**3.3.1 Endpoint and Request Protection**

The shared A2A client applies several controls to restrict outgoing communication:

- **Endpoint allowlisting**: Only exact registered specialist URLs are accepted.
- **Redirect blocking**: Automatic HTTP redirects are disabled during discovery and communication.
- **Proxy restrictions**: Environment-based proxy settings are disabled to maintain the intended direct communication path.

These controls help prevent requests from reaching arbitrary or unintended endpoints.

**Implementation:** `src/a2a/shared/client.py (validate_endpoint(), discover(), and send())`.

**3.3.2 Agent and Action Validation**

The A2A client validates each Agent Card before creating a client. It checks that the advertised endpoint matches the registered specialist URL, that the card supports A2A protocol version 1.0 with the JSON-RPC binding, and that it conforms to the A2A SDK schema.

The Concierge's A2A bridge also checks specialist names and requested actions against an allowlist. Unsupported specialists or operations are rejected before a request is sent.

**Implementation:** `src/a2a/shared/client.py` (`discover()`) and `src/a2a/deep_agents/a2a_execution.py` (`_consult_specialist()`).

**3.3.3 Timeouts and Resource Management**

The A2A client applies timeouts to Agent Card discovery, HTTP communication, and the overall asynchronous operation. It also closes the SDK client and HTTP client in `finally` blocks, including when communication fails.

**Implementation:** `src/a2a/shared/client.py` (`discover()` and `send()`).

**3.3.4 Local Server Access Restrictions**

The shared server restricts incoming requests to loopback clients, rejects requests containing an `Origin` header, and validates the HTTP Host against `127.0.0.1` and `localhost`. These controls limit access to the locally hosted specialist services.

**Implementation:** `src/a2a/shared/server.py` (`LocalAgentAccess` and `TrustedHostMiddleware`).

> Security limitations: These controls are intended for the current local deployment. The reviewed implementation uses HTTP and does not include HTTPS/TLS, authentication/authorization, or cryptographic Agent Card signature verification. These measures should be considered before exposing the services beyond the trusted local environment.

---

## 4. Model Context Protocol (MCP) Integration

PetCare AI also uses the Model Context Protocol (MCP) to provide shared tools to specialist agents.

A2A and MCP have different responsibilities in the architecture.

| Technology | Purpose in PetCare AI |
|---|---|
| **A2A** | Communication between independent AI agents |
| **MCP** | Access to shared tools and external pet-related resources |
| **Deep Agents** | Orchestration and coordination of agent workflows |

While A2A handles communication between independent agents, MCP provides a standardised way for agents to access shared tools.

The shared MCP infrastructure allows specialists to discover and invoke available pet-related tools, including:

- `search_pets_mcp`

- `get_breed_info_mcp`

- `search_pet_care_resources_mcp`

The resource service applies topic- and jurisdiction-specific source-selection rules when retrieving pet care, legal, and animal welfare information.

The detailed MCP architecture, implementation, available tools, and resource retrieval process are documented separately in the [MCP Integration documentation](/docs/MCP_INTEGRATION.md).

---

## 5. Deep Agents Concierge

The Deep Agents Concierge is the central orchestration component of PetCare AI.

Unlike an individual specialist, the Concierge handles the overall user request and coordinates the work required to answer it.

Its responsibilities include:

1. Understanding the user's question.
2. Identifying which specialist agents are relevant.
3. Delegating specialist tasks through A2A.
4. Collecting specialist results.
5. Using the Reviewer subagent to evaluate the gathered information.
6. Preparing the final response for the user.

The Concierge is designed to handle requests that may require one or more specialist agents.

For example, a question about choosing a dog could involve the Breed & Adoption Specialist, while a question about travelling internationally with a dog could involve the Pet Travel & Regulations Specialist.

### 5.1 Specialist Delegation

The Concierge delegates domain-specific tasks rather than implementing every specialist capability itself.

This provides several advantages:

- Specialist logic remains separated.
- Individual agents can be developed independently.
- New specialists can be added without redesigning the entire system.
- The Concierge can coordinate complex requests using multiple sources of information.

### 5.2 Reviewer Subagent

The Concierge also uses an internal Reviewer subagent.

The Reviewer is different from the four A2A specialists.

It is an internal subagent in the Deep Agents workflow rather than an independent A2A server.

Its purpose is to review the information gathered by the Concierge and identify potential problems before the final response is generated.

The Reviewer can provide feedback such as:

- Missing information.
- Unsupported or unclear claims.
- Incomplete regulatory findings.
- Information that needs further verification.
- Recommendations for improving the response.

The review process can produce a verdict:

| Verdict | Meaning |
|---|---|
| `APPROVE` | The gathered information is sufficiently supported for the response. |
| `REVISE` | The Concierge should address identified issues before producing the response. |

For example, during testing of a Finland-to-Sweden pet travel request, the Reviewer identified that some retrieved information did not establish that a particular tapeworm treatment was required for that specific route.

The feedback helped the Concierge avoid presenting an unsupported regulatory requirement as a definite fact.

The Reviewer therefore acts as an additional quality-control step in the orchestration workflow.

---

## 6. Deep Agents Execution Flow

The following sequence diagram illustrates the overall request flow through the Streamlit application, Deep Agents Concierge, A2A specialists, MCP tools, and Reviewer subagent.

### 6.1 Complete Concierge Workflow

```mermaid
sequenceDiagram
    autonumber

    actor User
    participant UI as Streamlit UI
    participant C as Deep Agents Concierge
    participant A2A as Shared A2A Client
    participant S as A2A Specialist
    participant MCP as MCP Server
    participant R as Reviewer Subagent

    User->>UI: Submit pet-related question
    UI->>C: Send user request

    C->>C: Analyse request and identify required expertise

    C->>A2A: Delegate specialist task
    A2A->>S: Send A2A task request

    S->>S: Execute specialist logic
    opt Specialist requires external tools
        S->>MCP: Invoke relevant MCP tool
        MCP-->>S: Return tool results
        S->>S: Process retrieved information
    end

    S-->>A2A: Return specialist result
    A2A-->>C: Return completed task result

    C->>R: Request review of gathered information
    R->>R: Evaluate accuracy, completeness and support
    R-->>C: Return APPROVE or REVISE verdict and feedback

    alt Reviewer returns REVISE
        C->>C: Consider and address review feedback
        Note over C: Further retrieval or clarification may be needed
    else Reviewer returns APPROVE
        C->>C: Continue response generation
    end

    C->>C: Prepare final response
    C-->>UI: Return final response
    UI-->>User: Display answer
```

**Note:** This diagram represents the logical workflow. The exact number of specialist calls and any additional retrieval or revision steps depend on the user's request and the agent's execution.

---

## 7. A2A Specialist Communication Flow

The following sequence diagram focuses specifically on the communication between the Concierge and an independent A2A specialist.

It illustrates the separation between the central orchestration logic and the specialist's domain-specific execution.

### 7.1 A2A Task Execution

```mermaid
sequenceDiagram
    autonumber

    participant C as Deep Agents Concierge
    participant Client as Shared A2A Client
    participant Server as Specialist A2A Server
    participant Logic as Specialist Logic
    participant MCP as MCP Server

    C->>Client: Send specialist request
    Client->>Server: Submit A2A task

    Server->>Logic: Execute specialist task

    opt MCP tools are required
        Logic->>MCP: Call relevant MCP tool
        MCP-->>Logic: Return tool result
    end

    Logic-->>Server: Return specialist result
    Server-->>Client: Return task result and state
    Client-->>C: Deliver specialist response

    Note over C: Use specialist result in the overall workflow
```

### 7.2 Task Completion

A2A tasks provide a structured way to represent specialist work.

The application can inspect the task state to determine whether the task has completed successfully.

A successful specialist execution is represented by:

`TASK_STATE_COMPLETED`

The Concierge can then use the returned specialist information as part of its response-generation workflow.

If a specialist task fails, the application should handle the failure rather than treating it as a successful result.

---

## 8. Example: Finland-to-Sweden Pet Travel Request

The following example illustrates how the different components work together.

**User request:**

> I live in Finland and want to travel to Sweden with my dog for a holiday. What documents, vaccinations, identification, and other requirements should I check before travelling?

### Execution process

1. The user submits the question through the Streamlit interface.
2. The Deep Agents Concierge analyses the request.
3. The Concierge identifies that the question concerns international pet travel and regulatory requirements.
4. The Concierge delegates the relevant work to the Pet Travel & Regulations Specialist through A2A.
5. The Travel Specialist retrieves information relevant to Finland and Sweden using the shared resource functionality.
6. The resource service applies the appropriate approved jurisdiction-specific domains.
7. The specialist returns its findings to the Concierge.
8. The Concierge sends the gathered information to the Reviewer subagent.
9. The Reviewer identifies gaps and unsupported claims in the retrieved information.
10. The Concierge uses the review feedback to produce a more cautious and useful response.
11. The final answer is displayed in the Streamlit interface.

### Verified implementation example

During development, the Finland-to-Sweden travel scenario was tested successfully.

The test demonstrated:

- Successful A2A communication with the Travel & Regulations Specialist.
- Successful retrieval of Finnish and Swedish jurisdiction-specific resources.
- Successful completion of the specialist task.
- Successful execution of the Reviewer subagent.
- A final Concierge response generated after the review.

The Reviewer returned `REVISE` because some retrieved findings did not establish all the requirements for the exact travel route.

The Concierge incorporated the review feedback and avoided presenting uncertain requirements as confirmed facts.

This demonstrated the value of combining specialist retrieval with an internal review process.

---

## 9. Testing and Validation

The A2A specialists and Deep Agents workflow were tested independently and through end-to-end requests.

### 9.1 Specialist Testing

| Component | Test scenario | Result |
|---|---|---|
| Breed & Adoption | Find suitable dog breeds based on lifestyle preferences | A2A task completed |
| Health & Care | Retrieve Finnish animal welfare information | A2A task completed |
| Pet Budget | Calculate monthly and annual dog ownership costs | A2A task completed |
| Pet Travel & Regulations | Retrieve Finland-to-Sweden pet travel information | A2A task completed |

The tests verified that each specialist could receive a request and execute its domain-specific task.

### 9.2 Deep Agents Testing

The Deep Agents workflow was tested using user requests that required specialist delegation and response review.

The testing verified:

- Concierge request handling.
- Specialist delegation through A2A.
- Retrieval of specialist results.
- Reviewer subagent execution.
- Reviewer feedback handling.
- Final response generation.

### 9.3 Testing Considerations

A completed A2A task does not automatically guarantee that the final answer is accurate or complete.

The system therefore separates:

- **Execution success:** whether the specialist successfully completed its task.
- **Information quality:** whether the retrieved information is relevant and sufficiently supported.
- **Response quality:** whether the Concierge produces an appropriate final answer.

This distinction is important when evaluating a multi-agent system.

---

## 10. Design Benefits

The combination of A2A and Deep Agents provides several architectural benefits.

### Separation of responsibilities

Each specialist focuses on a defined domain, while the Concierge manages overall coordination.

### Reusability

Shared A2A infrastructure and MCP integration reduce duplicated implementation code.

### Independent development

Specialist agents can be developed, tested, and maintained separately.

### Extensibility

Additional specialists can be introduced when new PetCare AI capabilities are required.

### Improved response quality

The Reviewer provides an additional evaluation step to identify missing information and unsupported claims.

### Trusted source selection

The resource service applies approved-domain rules to relevant regulatory and welfare searches.

---

## 11. Current Architecture Scope

This document focuses on the implementation and interaction of:

- A2A specialist agents.
- Shared A2A infrastructure.
- MCP tools and resource retrieval.
- Deep Agents Concierge.
- Reviewer subagent.
- The Streamlit request and response workflow.

The complete PetCare AI system architecture diagram, including the user interface, database, RAG components, model providers, and other application services, are documented separately in the [docs](/docs/) folder.

---

## 12. Summary

PetCare AI combines Deep Agents, A2A, and MCP to provide a modular multi-agent system.

The Deep Agents Concierge coordinates user requests and delegates domain-specific work to independent A2A specialists. The specialists use shared MCP tools when required to retrieve pet-related information and execute their tasks.

The Reviewer subagent adds a quality-control step by evaluating the information gathered before the Concierge generates its final response.

This architecture keeps specialist responsibilities separated while allowing the system to handle more complex pet-related questions through coordinated agent execution.