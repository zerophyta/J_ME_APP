
// lib/routes/chat_routes.dart
import 'package:flutter/material.dart';
import '../screens/chat_screen.dart';
import '../screens/group_chat_screen.dart';
import '../screens/secret_chat_screen.dart';
import '../screens/message_editing_screen.dart';
import '../screens/message_deletion_screen.dart';
import '../screens/forward_message_screen.dart';

final Map<String, WidgetBuilder> chatRoutes = {
  '/chat': (context) {
    final args = ModalRoute.of(context)?.settings.arguments;
    final data = args is Map<String, dynamic> ? args : const <String, dynamic>{};
    return ChatScreen(
      chatId: data['chatId'] as int? ?? 0,
      userId: data['userId'] as int? ?? 0,
      receiver: data['receiver'] is Map
          ? Map<String, dynamic>.from(data['receiver'] as Map)
          : const <String, dynamic>{},
    );
  },
  '/group_chat': (context) {
    final args = ModalRoute.of(context)?.settings.arguments;
    final data = args is Map<String, dynamic> ? args : const <String, dynamic>{};
    final rawMembers = data['members'];
    return GroupChatScreen(
      groupId: data['groupId'] as int? ?? 0,
      userId: data['userId'] as int? ?? 0,
      members: rawMembers is List
          ? rawMembers.whereType<int>().toList()
          : const <int>[],
    );
  },
  '/secret_chat': (context) {
    final args = ModalRoute.of(context)?.settings.arguments;
    final data = args is Map<String, dynamic> ? args : const <String, dynamic>{};
    return SecretChatScreen(
      chatId: data['chatId'] as int? ?? 0,
      userId: data['userId'] as int? ?? 0,
    );
  },
  '/message_editing': (context) {
    final args = ModalRoute.of(context)?.settings.arguments;
    final data = args is Map<String, dynamic> ? args : const <String, dynamic>{};
    return MessageEditingScreen(
      chatId: data['chatId'] as int? ?? 0,
      messageId: data['messageId'] as int? ?? 0,
      originalText: data['originalText'] as String? ?? '',
    );
  },
  '/message_deletion': (context) {
    final args = ModalRoute.of(context)?.settings.arguments;
    final data = args is Map<String, dynamic> ? args : const <String, dynamic>{};
    return MessageDeletionScreen(
      chatId: data['chatId'] as int? ?? 0,
      messageId: data['messageId'] as int? ?? 0,
    );
  },
  '/forward_message': (context) {
    final args = ModalRoute.of(context)?.settings.arguments;
    final data = args is Map<String, dynamic> ? args : const <String, dynamic>{};
    return ForwardMessageScreen(messageId: data['messageId'] as int? ?? 0);
  },
};
