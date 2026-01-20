# from channels.generic.websocket import WebsocketConsumer, AsyncWebsocketConsumer
# import json
# import os
# import django
# from asgiref.sync import async_to_sync

# os.environ.setdefault("DJANGO_SETTINGS_MODULE", "evcs_backend.settings")
# django.setup()



# class DashboardConsumer(WebsocketConsumer):
#     def connect(self):
#         self.accept()
#         self.send(text_data=json.dumps({
#             'message': 'Connected to Dashboard WebSocket'
#         }))

#     def disconnect(self, close_code):
#         print(f'connection closed with code: {close_code}');


#     def receive(self, text_data):
#         text_data_json = json.loads(text_data)
#         message = text_data_json.get("message")
#         sender = text_data_json.get("sender")
#         print(f"Received from {sender}: {message}")

#     # Send a dynamic response back to the client
#         self.send(text_data=json.dumps({
#          "message": f"Hello {sender}, I received your message: {message}"
#         }))

#     # # Broadcast to group 
#     # async_to_sync(self.channel_layer.group_send)(
#     #     self.room_group_name,
#     #     {
#     #         'type': 'chat_message',
#     #         'message': message,
#     #         'sender': sender
#     #     }
#     #          )

# # Handler for group messages
# def chat_message(self, event):
#     message = event['message']
#     sender = event.get('sender', 'Anonymous')

#     # Send to WebSocket
#     self.send(text_data=json.dumps({
#         'message': message,
#         'sender': sender
#     }))




#     # async def receive(self, text_data):
#     #     try:
#     #         data = json.loads(text_data)
#     #         # process message
#     #     except Exception as e:
#     #         print("Error:", e)
#     #         await self.close(code=1011)






from channels.generic.websocket import WebsocketConsumer, AsyncWebsocketConsumer
from asgiref.sync import async_to_sync
import json

class DashboardConsumer(WebsocketConsumer):
    def connect(self):
        self.room_group_name = "dashboard"
        async_to_sync(self.channel_layer.group_add)(
            self.room_group_name,
            self.channel_name
        )
        self.accept()

    def disconnect(self, close_code):
        async_to_sync(self.channel_layer.group_discard)(
            self.room_group_name,
            self.channel_name
        )

    def receive(self, text_data):
        text_data_json = json.loads(text_data)
        message = text_data_json.get("message")
        sender = text_data_json.get("sender")

        # Echo back to sender
        self.send(text_data=json.dumps({
            "message": f"Hello {sender}, I received your message: {message}"
        }))

        # Broadcast to group
        async_to_sync(self.channel_layer.group_send)(
            self.room_group_name,
            {
                "type": "chat_message",
                "message": message,
                "sender": sender
            }
        )

    def chat_message(self, event):
        message = event["message"]
        sender = event.get("sender", "Anonymous")

        self.send(text_data=json.dumps({
            "message": message,
            "sender": sender
        }))
