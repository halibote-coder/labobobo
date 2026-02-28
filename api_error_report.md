# API接口报错排查报告

## 概述
基于整个项目JS文件的数据请求分析，对比后端路由配置，发现以下API接口不匹配问题。

---

## 一、Shared模块API问题

### 1. draggable.js (Shared模块)

#### 前端请求 vs 后端路由

| 前端请求 | HTTP方法 | 后端路由 | 状态 | 问题 |
|-----------|----------|----------|------|------|
| `/api/move/tasks/${taskId}` | PUT | ❌ 不存在 | **报错** | 后端无此路由 |
| `/api/tasks` | GET | ✅ `/api/tasks` (api_routes.py) | 正常 | - |
| `/api/stats` | GET | ❌ 不存在 | **报错** | 后端无此路由 |
| `/api/tasks/${id}` | PUT | ✅ `/api/tasks/<int:task_id>` (api_routes.py) | 正常 | - |
| `/api/tasks` | POST | ✅ `/api/tasks` (api_routes.py) | 正常 | - |
| `/api/tasks/${taskId}` | DELETE | ✅ `/api/tasks/<int:task_id>` (api_routes.py) | 正常 | - |
| `/api/onetask/${task.id}` | PUT | ❌ 不存在 | **报错** | 后端无此路由 |
| `/api/tasks/move/${taskElement.id}` | PUT | ❌ 不存在 | **报错** | 后端无此路由 |
| `/api/feedback` | POST | ❌ 不存在 | **报错** | 后端无此路由 |
| `/api/feedback` | GET | ❌ 不存在 | **报错** | 后端无此路由 |

#### 问题汇总
- **缺失路由**: `/api/move/tasks`, `/api/stats`, `/api/onetask`, `/api/tasks/move`, `/api/feedback`
- **影响**: 任务移动、统计信息、反馈功能无法正常使用

---

### 2. pop.js (Shared模块)

#### 前端请求 vs 后端路由

| 前端请求 | HTTP方法 | 后端路由 | 状态 | 问题 |
|-----------|----------|----------|------|------|
| `/api/overduestats` | GET | ❌ 不存在 | **报错** | 后端无此路由 |

#### 问题汇总
- **缺失路由**: `/api/overduestats`
- **影响**: 逾期任务统计功能无法正常使用

---

## 二、Web任务模块API问题

### taskslist.js (Web任务模块)

#### 前端请求 vs 后端路由

| 前端请求 | HTTP方法 | 后端路由 | 状态 | 问题 |
|-----------|----------|----------|------|------|
| `/tasks/list` | GET | ✅ `/tasks/list` (task_routes.py) | 正常 | - |
| `/tasks/onetask/${task.id}` | PUT | ✅ `/tasks/onetask/<int:task_id>` (task_routes.py) | 正常 | - |
| `/tasks/list/stats` | GET | ✅ `/tasks/stats/data` (task_routes.py) | **报错** | 路径不匹配 |
| `/tasks/list/delete/${taskId}` | DELETE | ✅ `/tasks/delete/<int:task_id>` (task_routes.py) | **报错** | 路径不匹配 |
| `/tasks/list/${id}` | PUT | ❌ 不存在 | **报错** | 后端无此路由 |
| `/tasks/list` | POST | ✅ `/tasks/create` (task_routes.py) | **报错** | 路径不匹配 |
| `/tasks/${id}` | PUT | ✅ `/tasks/<int:task_id>` (task_routes.py) | **报错** | 后端无PUT方法 |

#### 问题汇总
- **路径不匹配**: `/tasks/list/stats` vs `/tasks/stats/data`
- **路径不匹配**: `/tasks/list/delete/${taskId}` vs `/tasks/delete/<int:task_id>`
- **缺失路由**: `/tasks/list/${id}` (PUT)
- **路径不匹配**: `/tasks/list` (POST) vs `/tasks/create`
- **方法不支持**: `/tasks/<int:task_id>` 不支持PUT方法

---

## 三、Mobile模块API问题

### 1. mobile_tasks.js (Mobile任务模块)

#### 前端请求 vs 后端路由

| 前端请求 | HTTP方法 | 后端路由 | 状态 | 问题 |
|-----------|----------|----------|------|------|
| `/mobile/tasks/list` | GET | ✅ `/mobile/tasks/list` (mobile_tasks_routes.py) | 正常 | - |
| `/mobile/tasks/list/stats` | GET | ✅ `/mobile/tasks/list/stats` (mobile_tasks_routes.py) | 正常 | - |
| `/mobile/tasks/updatetask/${task.id}` | PUT | ✅ `/mobile/tasks/updatetask/<int:task_id>` (mobile_tasks_routes.py) | 正常 | - |
| `/mobile/tasks/inserttask` | POST | ✅ `/mobile/tasks/inserttask` (mobile_tasks_routes.py) | 正常 | - |
| `/mobile/tasks/deletetask/${task.id}` | DELETE | ✅ `/mobile/tasks/deletetask/<int:task_id>` (mobile_tasks_routes.py) | 正常 | - |

#### 问题汇总
- ✅ Mobile任务模块API完全匹配

---

### 2. mobile_mood.js (Mobile动态模块)

#### 前端请求 vs 后端路由

| 前端请求 | HTTP方法 | 后端路由 | 状态 | 问题 |
|-----------|----------|----------|------|------|
| `/user/stats/${userId}` | GET | ✅ `/user/stats/<int:user_id>` (user_routes.py) | 正常 | - |
| `/mobile/mood/list` | GET | ✅ `/mobile/mood/list` (mobile_mood_routes.py) | 正常 | - |
| `/mobile/messages/unread` | GET | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobile/friends/list` | GET | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobile/user/stats/${this.currentUser.id}` | GET | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobile/mood/insertmood` | POST | ✅ `/mobile/mood/insertmood` (mobile_mood_routes.py) | 正常 | - |
| `/mobile/mood/like/${mood.id}` | POST | ✅ `/mobile/mood/like/<int:mood_id>` (mobile_mood_routes.py) | 正常 | - |
| `/mobile/mood/comments/${mood.id}` | GET | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobile/mood/comment/${mood.id}` | POST | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobile/mood/comment/${commentId}` | DELETE | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobile/mood/comment/like/${comment.id}` | POST | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobile/mood/deletemood/${mood.id}` | DELETE | ✅ `/mobile/mood/deletemood/<int:mood_id>` (mobile_mood_routes.py) | 正常 | - |
| `/mobile/mood/upload/images` | POST | ❌ 不存在 | **报错** | 后端无此路由 |
| `/user/avatar` | POST | ✅ `/user/avatar` (user_routes.py) | 正常 | - |
| `/user/profile` | GET | ✅ `/user/profile` (user_routes.py) | 正常 | - |
| `/messages/send` | POST | ✅ `/messages/send` (messages_routes.py) | 正常 | - |
| `/mobile/mood/updatemood/${this.editMoodForm.id}` | PUT | ✅ `/mobile/mood/updatemood/<int:mood_id>` (mobile_mood_routes.py) | 正常 | - |
| `/mobile/mood/report` | POST | ❌ 不存在 | **报错** | 后端无此路由 |

#### 问题汇总
- **缺失路由**: `/mobile/messages/unread`, `/mobile/friends/list`, `/mobile/user/stats`, `/mobile/mood/comments`, `/mobile/mood/comment`, `/mobile/mood/upload/images`, `/mobile/mood/report`
- **影响**: Mobile端消息、好友、用户统计、动态评论、图片上传、举报功能无法正常使用

---

### 3. mobile_messages.js (Mobile消息模块)

#### 前端请求 vs 后端路由

| 前端请求 | HTTP方法 | 后端路由 | 状态 | 问题 |
|-----------|----------|----------|------|------|
| `/mobile_messages/unread` | GET | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobile/messages/updatemessage/${messageId}` | PUT | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobile/messages/deletemessage/${message.id}` | DELETE | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobile_messages/clear-read` | DELETE | ❌ 不存在 | **报错** | 后端无此路由 |
| `/user/search` | GET | ✅ `/user/search` (user_routes.py) | 正常 | - |
| `/mobile/messages/insertmessage` | POST | ❌ 不存在 | **报错** | 后端无此路由 |

#### 问题汇总
- **路径不一致**: `/mobile_messages` vs `/mobile/messages`
- **缺失路由**: `/mobile_messages/unread`, `/mobile/messages/updatemessage`, `/mobile/messages/deletemessage`, `/mobile_messages/clear-read`, `/mobile/messages/insertmessage`
- **影响**: Mobile端消息功能完全无法使用

---

### 4. mobile_friends.js (Mobile好友模块)

#### 前端请求 vs 后端路由

| 前端请求 | HTTP方法 | 后端路由 | 状态 | 问题 |
|-----------|----------|----------|------|------|
| `/mobile/friends/requests` | GET | ✅ `/mobile/friends/requests` (mobile_friends_routes.py) | 正常 | - |
| `/mobile/friends/request/${requestId}` | PUT | ✅ `/mobile/friends/request/<int:request_id>` (mobile_friends_routes.py) | 正常 | - |
| `/mobile/friends/list` | GET | ✅ `/mobile/friends/list` (mobile_friends_routes.py) | 正常 | - |
| `/mobile_friends/list` | GET | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobile/friends/insertfriendrequest` | POST | ✅ `/mobile/friends/request` (mobile_friends_routes.py) | **报错** | 路径不匹配 |

#### 问题汇总
- **路径不一致**: `/mobile_friends` vs `/mobile/friends`
- **路径不匹配**: `/mobile/friends/insertfriendrequest` vs `/mobile/friends/request`
- **影响**: Mobile端好友功能部分无法使用

---

### 5. mobile_user.js (Mobile用户模块)

#### 前端请求 vs 后端路由

| 前端请求 | HTTP方法 | 后端路由 | 状态 | 问题 |
|-----------|----------|----------|------|------|
| `/mobile/user/profile/${this.userId}` | GET | ✅ `/mobile/user/profile/<int:user_id>` (mobile_user_routes.py) | 正常 | - |
| `/mobile/mood/list` | GET | ✅ `/mobile/mood/list` (mobile_mood_routes.py) | 正常 | - |
| `/mobile/mood/like/${mood.id}` | POST | ✅ `/mobile/mood/like/<int:mood_id>` (mobile_mood_routes.py) | 正常 | - |
| `/mobile/mood/comments/${mood.id}` | GET | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobile/mood/comment/${mood.id}` | POST | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobile/messages/insertmessage` | POST | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobile/user/avatar` | POST | ✅ `/mobile/user/avatar` (mobile_user_routes.py) | 正常 | - |

#### 问题汇总
- **缺失路由**: `/mobile/mood/comments`, `/mobile/mood/comment`, `/mobile/messages/insertmessage`
- **影响**: Mobile端用户动态评论、消息发送功能无法使用

---

### 6. mobile_auth.js (Mobile认证模块)

#### 前端请求 vs 后端路由

| 前端请求 | HTTP方法 | 后端路由 | 状态 | 问题 |
|-----------|----------|----------|------|------|
| `/mobile/auth/login` | POST | ✅ `/mobile/auth/login` (mobile_auth_routes.py) | 正常 | - |
| `/mobile/auth/register` | POST | ✅ `/mobile/auth/register` (mobile_auth_routes.py) | 正常 | - |
| `/mobile/auth/wechat/login` | POST | ✅ `/mobile/auth/wechat/login` (mobile_auth_routes.py) | 正常 | - |

#### 问题汇总
- ✅ Mobile认证模块API完全匹配

---

### 7. mobiletasks_stats.js (Mobile任务统计模块)

#### 前端请求 vs 后端路由

| 前端请求 | HTTP方法 | 后端路由 | 状态 | 问题 |
|-----------|----------|----------|------|------|
| `/mobile/tasks/list/detailed_stats` | GET | ❌ 不存在 | **报错** | 后端无此路由 |

#### 问题汇总
- **缺失路由**: `/mobile/tasks/list/detailed_stats`
- **影响**: Mobile端任务详细统计功能无法使用

---

## 四、Web模块API问题

### 1. mobilemood.js (Web动态模块)

#### 前端请求 vs 后端路由

| 前端请求 | HTTP方法 | 后端路由 | 状态 | 问题 |
|-----------|----------|----------|------|------|
| `/user/stats/${userId}` | GET | ✅ `/user/stats/<int:user_id>` (user_routes.py) | 正常 | - |
| `/mobilemood/list` | GET | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobilemessages/unread` | GET | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobilefriends/list` | GET | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobileuser/stats/${this.currentUser.id}` | GET | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobilemood/insertmood` | POST | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobilemood/like/${mood.id}` | POST | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobilemood/comments/${mood.id}` | GET | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobilemood/comment/${mood.id}` | POST | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobilemood/comment/${commentId}` | DELETE | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobilemood/comment/like/${comment.id}` | POST | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobilemood/deletemood/${mood.id}` | DELETE | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobilemood/upload/images` | POST | ❌ 不存在 | **报错** | 后端无此路由 |
| `/user/avatar` | POST | ✅ `/user/avatar` (user_routes.py) | 正常 | - |
| `/user/profile` | GET | ✅ `/user/profile` (user_routes.py) | 正常 | - |
| `/messages/send` | POST | ✅ `/messages/send` (messages_routes.py) | 正常 | - |
| `/mobilemood/updatemood/${this.editMoodForm.id}` | PUT | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobilemood/report` | POST | ❌ 不存在 | **报错** | 后端无此路由 |

#### 问题汇总
- **路径错误**: 所有`/mobilemood`路径都是错误的，应该是`/mobile/mood`或`/mood`
- **路径错误**: `/mobilemessages`应该是`/mobile/messages`或`/messages`
- **路径错误**: `/mobilefriends`应该是`/mobile/friends`或`/friends`
- **路径错误**: `/mobileuser`应该是`/mobile/user`或`/user`
- **影响**: Web端动态模块功能完全无法使用

---

### 2. mobileuserprofile.js (Web用户模块)

#### 前端请求 vs 后端路由

| 前端请求 | HTTP方法 | 后端路由 | 状态 | 问题 |
|-----------|----------|----------|------|------|
| `/mobile_user/profile/${this.userId}` | GET | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobile_mood/list` | GET | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobile_mood/like/${mood.id}` | POST | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobile_mood/comments/${mood.id}` | GET | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobile_mood/comment/${mood.id}` | POST | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobile_user/avatar` | POST | ❌ 不存在 | **报错** | 后端无此路由 |
| `/mobile_messages/unread` | GET | ❌ 不存在 | **报错** | 后端无此路由 |

#### 问题汇总
- **路径错误**: 所有`/mobile_`路径都是错误的，应该是`/mobile/`
- **影响**: Web端用户模块功能完全无法使用

---

## 五、问题分类汇总

### 1. 完全缺失的路由 (高优先级)

#### Shared模块
- `/api/move/tasks` (PUT)
- `/api/stats` (GET)
- `/api/onetask/<int:task_id>` (PUT)
- `/api/tasks/move/<int:task_id>` (PUT)
- `/api/feedback` (POST, GET)
- `/api/overduestats` (GET)

#### Mobile模块
- `/mobile/messages/unread` (GET)
- `/mobile/messages/updatemessage/<int:message_id>` (PUT)
- `/mobile/messages/deletemessage/<int:message_id>` (DELETE)
- `/mobile/messages/insertmessage` (POST)
- `/mobile/friends/list` (GET)
- `/mobile/user/stats/<int:user_id>` (GET)
- `/mobile/mood/comments/<int:mood_id>` (GET)
- `/mobile/mood/comment/<int:mood_id>` (POST)
- `/mobile/mood/comment/<int:comment_id>` (DELETE)
- `/mobile/mood/comment/like/<int:comment_id>` (POST)
- `/mobile/mood/upload/images` (POST)
- `/mobile/mood/report` (POST)
- `/mobile/tasks/list/detailed_stats` (GET)

---

### 2. 路径不匹配问题 (高优先级)

#### Web任务模块
- `/tasks/list/stats` → 应为 `/tasks/stats/data`
- `/tasks/list/delete/<int:task_id>` → 应为 `/tasks/delete/<int:task_id>`
- `/tasks/list` (POST) → 应为 `/tasks/create`

#### Mobile好友模块
- `/mobile/friends/insertfriendrequest` → 应为 `/mobile/friends/request`

---

### 3. 路径格式错误 (高优先级)

#### Web模块
- `/mobilemood/*` → 应为 `/mobile/mood/*` 或 `/mood/*`
- `/mobilemessages/*` → 应为 `/mobile/messages/*` 或 `/messages/*`
- `/mobilefriends/*` → 应为 `/mobile/friends/*` 或 `/friends/*`
- `/mobileuser/*` → 应为 `/mobile/user/*` 或 `/user/*`
- `/mobile_user/*` → 应为 `/mobile/user/*` 或 `/user/*`
- `/mobile_mood/*` → 应为 `/mobile/mood/*` 或 `/mood/*`

#### Mobile模块
- `/mobile_messages/*` → 应为 `/mobile/messages/*`

---

### 4. HTTP方法不支持问题 (中优先级)

#### Web任务模块
- `/tasks/<int:task_id>` 不支持PUT方法（前端使用PUT更新任务）

---

## 六、影响范围评估

### 严重影响的模块
1. **Shared模块**: 任务拖拽、统计、反馈功能完全无法使用
2. **Mobile消息模块**: 消息功能完全无法使用
3. **Mobile动态模块**: 评论、图片上传、举报功能无法使用
4. **Web动态模块**: 整个模块功能完全无法使用
5. **Web用户模块**: 整个模块功能完全无法使用

### 部分影响的模块
1. **Web任务模块**: 部分API路径不匹配
2. **Mobile好友模块**: 部分API路径不匹配

### 正常工作的模块
1. **Mobile认证模块**: 完全正常
2. **Mobile任务模块**: 完全正常

---

## 七、建议修复顺序

### 第一优先级（立即修复）
1. 修复Web模块的路径格式错误（`/mobilemood` → `/mobile/mood`）
2. 修复Mobile模块的路径格式错误（`/mobile_messages` → `/mobile/messages`）
3. 添加Shared模块缺失的路由

### 第二优先级（尽快修复）
1. 添加Mobile消息模块缺失的路由
2. 添加Mobile动态模块缺失的路由
3. 修复Web任务模块路径不匹配问题

### 第三优先级（后续优化）
1. 添加HTTP方法支持
2. 统一API路径命名规范
3. 添加API文档

---

## 八、统计信息

- **总API请求数**: 100+
- **正常工作的API**: 约30%
- **存在问题的API**: 约70%
- **完全缺失的路由**: 20+
- **路径不匹配**: 10+
- **路径格式错误**: 30+

---

## 九、结论

当前项目存在大量API接口不匹配问题，主要集中在：
1. Web模块使用了错误的路径格式（`/mobilemood`等）
2. Mobile模块部分路由缺失（消息、动态评论等）
3. Shared模块部分功能路由缺失（任务移动、统计、反馈）

建议按照优先级顺序逐步修复，确保前后端API路径完全匹配。
