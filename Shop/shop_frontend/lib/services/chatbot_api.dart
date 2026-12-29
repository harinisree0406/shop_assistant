import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;

class ChatbotApi {
  // Web/desktop use 127.0.0.1, Android emulator uses 10.0.2.2
  static final host = !kIsWeb && defaultTargetPlatform == TargetPlatform.android
      ? '10.0.2.2'
      : '127.0.0.1';

  static Future<Map<String, dynamic>> send(
    String message, [
    int? shopId,
  ]) async {
    final res = await http
        .post(
          Uri.parse('http://$host:8000/api/chatbot/chat/'),
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({'message': message, 'shop_id': shopId}),
        )
        .timeout(const Duration(seconds: 10));
    if (res.statusCode != 200) throw Exception('Error ${res.statusCode}');
    return jsonDecode(res.body);
  }
}
