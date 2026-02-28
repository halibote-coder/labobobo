---
name: "auto-fullstack-dev"
description: "Automates full-stack development: creates tables, implements frontend/backend, tests, improves UX, optimizes operations. Invoke when user requests automated feature development or complete implementation."
---

# Auto Full-Stack Development

This skill automates the complete full-stack development process for feature implementation.

## When to Invoke

- User requests automated feature development
- User wants complete implementation from database to UI
- User mentions "auto create", "auto implement", "full automation"
- User requests continuous coding with iterative improvements

## Development Workflow

### Phase 1: Database Design and Creation

1. **Analyze Requirements**
   - Extract data models from user requirements
   - Identify entities, relationships, and fields
   - Determine data types and constraints

2. **Create Database Tables**
   - Use BaseMySql for database operations
   - Follow MySQL version constraints (no multiple TIMESTAMP with CURRENT_TIMESTAMP)
   - Use underscore naming for tables and columns
   - Include proper indexes for performance
   - Add created_at and updated_at fields

3. **Table Structure Example**
   ```sql
   CREATE TABLE `task` (
     `id` INT AUTO_INCREMENT PRIMARY KEY,
     `name` VARCHAR(255) NOT NULL,
     `description` TEXT,
     `status` VARCHAR(50) DEFAULT 'pending',
     `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
     `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
     INDEX `idx_status` (`status`)
   ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
   ```

### Phase 2: Backend API Implementation

1. **Create Backend Routes**
   - Follow existing route patterns in the codebase
   - Include required imports:
     ```python
     from core.config import BaseMySql
     from frontend.auth import token_required
     ```
   - Implement CRUD operations (Create, Read, Update, Delete)
   - Use consistent API response format:
     ```python
     {
       'code': 0,
       'message': 'success',
       'data': {
         'items': data_list,
         'has_more': boolean
       }
     }
     ```

2. **API Endpoints Pattern**
   - GET /api/tasks - List tasks with pagination
   - POST /api/tasks - Create new task
   - PUT /api/tasks/<id> - Update task
   - DELETE /api/tasks/<id> - Delete task
   - GET /api/tasks/<id> - Get task details

3. **Error Handling**
   - Use try-except blocks for database operations
   - Return appropriate error codes and messages
   - Validate input data before processing

### Phase 3: Frontend Implementation

1. **Create Vue Components**
   - Follow existing component patterns
   - Use underscore naming for files and methods
   - Preserve `{% raw %}` and `{% endraw %}` tags in templates
   - Implement responsive design with CSS Grid and Flexbox

2. **Component Structure**
   ```javascript
   new Vue({
     el: '#app',
     data: {
       items: [],
       loading: false,
       pagination: {
         page: 1,
         page_size: 20,
         has_more: false
       }
     },
     methods: {
       fetchData: async function() {
         this.loading = true;
         try {
           const response = await fetch('/api/tasks?page=' + this.pagination.page);
           const result = await response.json();
           if (result.code === 0) {
             this.items = result.data.items;
             this.pagination.has_more = result.data.has_more;
           }
         } catch (error) {
           window.showNotification('加载失败', 'error');
         } finally {
           this.loading = false;
         }
       },
       createItem: async function() {
         // Implementation
       },
       updateItem: async function(item) {
         // Implementation
       },
       deleteItem: async function(id) {
         window.confirmDialog('确定删除吗？', async () => {
           // Implementation
         });
       }
     },
     mounted: function() {
       this.fetchData();
     }
   });
   ```

3. **UI Methods**
   - Use `window.showNotification(message, type)` for notifications
   - Use `window.confirmDialog(message, callback)` for confirmations
   - Implement loading states for better UX

### Phase 4: Bug Detection and Testing

1. **Code Review**
   - Check for common bugs: null pointer exceptions, SQL injection, XSS
   - Verify error handling is complete
   - Check edge cases and boundary conditions

2. **Automated Testing**
   - Test all API endpoints with various inputs
   - Test frontend user interactions
   - Test responsive design across devices
   - Verify data flow from UI to database

3. **Run Lint and Type Check**
   - Execute lint commands if available (e.g., npm run lint, ruff)
   - Execute type check commands if available (e.g., npm run typecheck)
   - Fix any issues found

### Phase 5: User Experience Improvements

1. **UI/UX Enhancements**
   - Add loading indicators for async operations
   - Implement proper error messages and user feedback
   - Add confirmation dialogs for destructive actions
   - Optimize page load times and response times
   - Implement smooth transitions and animations

2. **Accessibility**
   - Ensure keyboard navigation works
   - Add proper ARIA labels
   - Use semantic HTML
   - Test with screen readers

3. **Mobile Responsiveness**
   - Test on different screen sizes
   - Ensure touch targets are large enough
   - Optimize for mobile data usage
   - Implement mobile-specific features if needed

### Phase 6: Operations and Analytics

1. **Data Analytics**
   - Add tracking for user actions
   - Implement usage statistics
   - Create dashboards for monitoring
   - Add export functionality for data

2. **Performance Optimization**
   - Optimize database queries
   - Implement caching where appropriate
   - Add pagination for large datasets
   - Optimize asset loading

3. **Admin Features**
   - Add bulk operations
   - Implement advanced filtering and search
   - Add data export/import capabilities
   - Create admin management interfaces

## Continuation Protocol

If the model reaches its thinking limit during any phase:

1. **Save Current State**
   - Document what has been completed
   - List pending tasks
   - Note any issues or blockers

2. **User Prompt**
   - Output: "继续" (Continue)
   - This signals to resume from where we left off

3. **Resume Process**
   - Review saved state
   - Continue with the next pending task
   - Maintain context from previous work

## Code Quality Standards

- **Naming**: Use underscores (_) for files and methods, not hyphens (-)
- **Comments**: Only add comments when explicitly requested
- **Imports**: Include required dependencies in every relevant file
- **Error Handling**: Always implement proper error handling
- **Security**: Never expose secrets or keys in code
- **Testing**: Verify all functionality works end-to-end

## Example Invocation

User: "我需要实现一个任务管理功能，包括创建任务、查看任务列表、更新任务状态、删除任务"

This skill will:
1. Create `task` table with appropriate fields
2. Implement backend API endpoints for CRUD operations
3. Create Vue frontend components with responsive design
4. Test all functionality and fix bugs
5. Improve UX with loading states, notifications, confirmations
6. Add analytics and admin features for operations
7. Continue automatically if thinking limit is reached

## Output Format

- Deliver complete, production-ready code
- No explanations unless requested
- All code meets specified requirements
- System changes are applied automatically
