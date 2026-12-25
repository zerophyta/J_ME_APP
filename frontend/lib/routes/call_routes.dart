import 'package:flutter/material.dart';
import '../screens/call_screen.dart';
import '../screens/group_call_screen.dart';

final Map<String, WidgetBuilder> callRoutes = {
  '/calls': (context) => const CallScreen(),
  '/group_call': (context) {
    final args = ModalRoute.of(context)?.settings.arguments;
    final data = args is Map<String, dynamic> ? args : const <String, dynamic>{};
    return GroupCallScreen(
      groupId: data['groupId'] as int? ?? 0,
      userId: data['userId'] as int? ?? 0,
      initialCallType: data['initialCallType'] as String? ?? 'group_voice',
    );
  },
};