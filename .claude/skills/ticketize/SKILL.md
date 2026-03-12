---
name: ticketize
description: Create a Jira ticket from an idea - analyzes the request, researches the codebase, checks for duplicates, and drafts a ticket for approval. Use when the user says "make a ticket for", "create an issue for", "file a bug for", or wants to turn an idea into a Jira ticket.
---

Create a Jira ticket from the following idea: $ARGUMENTS

Follow these steps:

### 1. Analyze the Request
- Parse the idea provided in $ARGUMENTS
- Determine the appropriate issue type: Bug, Story, or Task
- If the idea is vague, ask the user clarifying questions before proceeding

### 2. Research the Codebase
- Based on the idea, identify which files, modules, and areas of the codebase are relevant
- Read key files to understand the current state and what would need to change
- Note any related existing patterns or conventions that the ticket should follow

### 3. Search for Related Tickets
- Use the Jira MCP tool to search for existing tickets that might overlap or relate to this idea
- Flag any duplicates or related tickets to the user before creating

### 4. Draft the Ticket
Present the following to the user for approval before creating:

- **Project**: Determine from the current branch naming convention (e.g. PROJ)
- **Type**: Bug / Story / Task
- **Summary**: Clear, concise title (imperative mood, under 80 chars)
- **Description**: Structured as:
  - **Context**: Why this matters / what problem it solves
  - **Current behavior** (for bugs): What happens now
  - **Expected behavior**: What should happen after implementation
  - **Technical notes**: Relevant files, modules, and implementation hints discovered in step 2
- **Acceptance Criteria**: Concrete, testable checklist items
- **Labels/Components**: Suggest based on the area of the codebase affected

### 5. Wait for Approval
- Present the draft to the user
- Wait for explicit approval or requested changes before creating
- Incorporate any feedback and re-present if changes were requested

### 6. Create the Ticket
- Use the Jira MCP tool to create the issue with all the drafted fields
- Assign the ticket to the current user (look up via Jira MCP first)
- If there are related tickets found in step 3, add issue links
- Print the created ticket ID and URL for the user
