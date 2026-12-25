import 'package:flutter/material.dart';
import '../screens/media_screen.dart';

final Map<String, WidgetBuilder> mediaRoutes = {
  '/media': (context) {
    final args = ModalRoute.of(context)?.settings.arguments;
    final data = args is Map<String, dynamic> ? args : const <String, dynamic>{};
    return MediaScreen(
      chatId: data['chatId'] as int? ?? 0,
      senderId: data['senderId'] as int? ?? 0,
    );
  },
};
