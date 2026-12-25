import 'package:flutter/material.dart';
import '../screens/group_chat_screen.dart';

final Map<String, WidgetBuilder> groupRoutes = {
  '/groups': (context) {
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
};
