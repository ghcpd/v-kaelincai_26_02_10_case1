"""端到端测试脚本"""
from src.chat_service import CustomerServiceChatService
import json

# 创建服务
service = CustomerServiceChatService()

# 创建会话
session = service.create_session('user_001', 'agent_001')
sid = session.session_id

# 发送包含敏感信息的消息
service.send_message(sid, 'user', 'I cannot login, my password is Secret123!')
service.send_message(sid, 'agent', 'Let me help you')
service.send_message(sid, 'user', 'The verification code is 789456')
service.send_message(sid, 'user', 'My API token: sk_live_abc123xyz')

# 获取历史记录
history = service.get_chat_history(sid)
print('聊天历史记录（敏感信息应已被掩码）:')
for msg in history:
    print(f'{msg.sender}: {msg.content}')

print('\n验证敏感数据是否被掩码:')
all_content = ' '.join([m.content for m in history])
print(f'Secret123是否存在: {"Secret123" in all_content}')
print(f'789456是否存在: {"789456" in all_content}')
print(f'sk_live_abc123xyz是否存在: {"sk_live_abc123xyz" in all_content}')

# 导出测试
export = service.export_chat_transcript(sid)
export_data = json.loads(export)
print(f'\n导出的消息数量: {len(export_data["messages"])}')
print(f'导出内容是否含敏感数据: {"Secret123" in export or "789456" in export or "sk_live" in export}')
print('\n测试结论: 所有敏感数据均已成功掩码' if not ("Secret123" in all_content or "789456" in all_content or "sk_live_abc123xyz" in all_content) else '测试失败: 仍存在未掩码的敏感数据')
