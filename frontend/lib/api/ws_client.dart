import 'dart:convert';
import 'package:web_socket_channel/web_socket_channel.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

class WsClient {
  WebSocketChannel? _channel;
  String? token;
  static const FlutterSecureStorage _secureStorage = FlutterSecureStorage();

  Future<void> _loadToken() async {
    token ??= await _secureStorage.read(key: 'auth_token');
  }

  void setToken(String authToken) {
    token = authToken;
  }

  Future<void> connectUser({required int userId}) async {
    await _loadToken();
    if (token == null) return;
    _channel = WebSocketChannel.connect(
      Uri.parse("ws://127.0.0.1:8000/ws/user/$userId").replace(
        queryParameters: {"token": token!},
      ),
    );
  }

  Future<void> connectChat({required int chatId}) async {
    await _loadToken();
    if (token == null) return;
    _channel = WebSocketChannel.connect(
      Uri.parse("ws://127.0.0.1:8000/ws/chat/$chatId").replace(
        queryParameters: {"token": token!},
      ),
    );
  }

  Future<void> connectCall({required int userId, required int chatId}) async {
    await _loadToken();
    if (token == null) return;
    _channel = WebSocketChannel.connect(
      Uri.parse(
        "ws://127.0.0.1:8000/user/$userId/chats/$chatId/calls/ws",
      ).replace(queryParameters: {"token": token!}),
    );
  }

  Stream<dynamic> get stream =>
      _channel?.stream.map((event) => jsonDecode(event)) ??
      Stream<dynamic>.empty();

  void send(Map<String, dynamic> data) {
    _channel?.sink.add(jsonEncode(data));
  }

  void dispose() {
    _channel?.sink.close();
  }

  // Messaging
  void sendUserMessage(int receiverId, String content) {
    send({"receiver_id": receiverId, "content": content});
  }

  void sendGroupMessage(int senderId, String content) {
    send({"sender_id": senderId, "content": content});
  }

  void sendTyping(int chatId, int senderId) {
    send({"type": "typing", "chat_id": chatId, "sender_id": senderId});
  }

  // Call signaling
  void sendCallSignal(int senderId, int receiverId, String signalData) {
    send({"type": "call_signal", "sender_id": senderId, "receiver_id": receiverId, "signal_data": signalData});
  }

  void sendCallEnd(int senderId, int receiverId) {
    send({"type": "call_end", "sender_id": senderId, "receiver_id": receiverId});
  }

  void sendCallAccept(int senderId, int receiverId) {
    send({"type": "call_accept", "sender_id": senderId, "receiver_id": receiverId});
  }

  void sendCallReject(int senderId, int receiverId) {
    send({"type": "call_reject", "sender_id": senderId, "receiver_id": receiverId});
  }

  void sendCallBusy(int senderId, int receiverId) {
    send({"type": "call_busy", "sender_id": senderId, "receiver_id": receiverId});
  }

  void sendCallMissed(int senderId, int receiverId) {
    send({"type": "call_missed", "sender_id": senderId, "receiver_id": receiverId});
  }

  void sendCallTimeout(int senderId, int receiverId) {
    send({"type": "call_timeout", "sender_id": senderId, "receiver_id": receiverId});
  }

  void sendCallCancel(int senderId, int receiverId) {
    send({"type": "call_cancel", "sender_id": senderId, "receiver_id": receiverId});
  }

  void sendCallEndAll(int senderId) {
    send({"type": "call_end_all", "sender_id": senderId});
  }

  void sendCallEndGroup(int senderId, int groupId) {
    send({"type": "call_end_group", "sender_id": senderId, "group_id": groupId});
  }

  void sendCallEndPrivate(int senderId, int receiverId) {
    send({"type": "call_end_private", "sender_id": senderId, "receiver_id": receiverId});
  }

  void startVoiceCall(int senderId, int receiverId) {
    send({"type": "start_voice_call", "sender_id": senderId, "receiver_id": receiverId});
  }

  void startVideoCall(int senderId, int receiverId) {
    send({"type": "start_video_call", "sender_id": senderId, "receiver_id": receiverId});
  }

  void sendCallEndBroadcast(int senderId, int broadcastId) {
    send({"type": "call_end_broadcast", "sender_id": senderId, "broadcast_id": broadcastId});
  }

  void sendUserAttachment(int receiverId, String filePath) {
  send({
    "type": "user_attachment","receiver_id": receiverId,"file_path": filePath});
  }

}

