# PetCare AI – Initial MCP Research

## 1. Purpose

PetCare AI is exploring the use of Model Context Protocol (MCP) servers to provide real-time external information.

The initial research focuses on two capabilities:

- Weather information
- Location and place information

These capabilities may be used by the PetCare AI agent to provide more useful and context-aware responses.

---

## 2. Planned MCP Capabilities

### Weather

A Weather MCP server could provide information such as:

- Current weather
- Weather forecasts
- Temperature
- Rain or snow
- Extreme weather conditions

Example:

> "What will the weather be like in Helsinki tomorrow for a dog walk?"

The agent would use the location provided by the user to request weather information.

---

### Location and Places

A Location MCP server could help the agent search for places near a location provided by the user.

Potential searches include:

- Veterinarians
- Emergency veterinary services
- Dog parks
- Grooming services
- Pet spas
- Pet-friendly hotels
- Pet stores
- Other relevant pet services

Example:

> "Find a veterinarian near Kamppi, Helsinki."

---

## 3. Location Privacy Rule

PetCare AI must not automatically access or infer the user's real-world location.

The agent must not access:

- GPS or device location
- IP-based location
- Background location data
- Browser location automatically

Instead, location-based tools may only use a location explicitly provided by the user.

Examples:

- Helsinki
- Kamppi, Helsinki
- Pasila
- A specific address
- A landmark

For example:

> User: "Find a dog park near Pasila, Helsinki."

The agent may send **"Pasila, Helsinki"** to the Location MCP server.

The agent does not need access to the user's actual physical location.

---

## 4. Weather MCP Research

The team is investigating Weather MCP servers that can provide reliable weather information.

The selected server should ideally:

- Be from a trusted and identifiable source
- Have publicly available documentation
- Be actively maintained
- Provide reliable weather data
- Support locations provided by users
- Have suitable tools for PetCare AI
- Require only the minimum necessary permissions

A Weather MCP server has not yet been finally selected.

---

## 5. Location and Places MCP Research

The team is investigating MCP servers that can search for geographical locations and points of interest.

The selected server should ideally support:

- Geocoding of user-provided locations
- Searching for nearby points of interest
- Relevant categories such as veterinarians and parks
- International locations, including Finland
- Read-only access where possible

Potential data sources and MCP implementations will be evaluated before a final decision is made.

A Location MCP server has not yet been finally selected.

---

## 6. Selection Criteria

Before selecting an MCP server, the following areas will be evaluated:

### Trust and Source

- Who maintains the server?
- Is the source publicly available?
- Is the package or server identity verifiable?

### Security

- What tools does the server expose?
- What permissions are required?
- Can unnecessary capabilities be avoided?

### Privacy

- Does the server require access to the user's actual location?
- Can it work using only user-provided locations?

### Functionality

- Does it provide the tools needed by PetCare AI?
- Are the results useful and reliable?

### Maintenance

- Is the project actively maintained?
- Is the documentation available and understandable?

---

## 7. Current Status and Next Steps

Current status:

- Weather MCP candidates are being researched.
- Location and Places MCP candidates are being researched.
- No final MCP server has been selected yet.

Next steps:

1. Identify suitable Weather MCP candidates.
2. Identify suitable Location and Places MCP candidates.
3. Review their repositories, maintainers and documentation.
4. Compare their tools, security and privacy implications.
5. Select the most suitable server or servers for PetCare AI.
6. Test the selected MCP servers.
7. Document the final integration decision.