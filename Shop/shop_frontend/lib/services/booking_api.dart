import 'dart:convert';

import 'package:http/http.dart' as http;

import 'chatbot_api.dart';

class BookingApi {
  static Uri url(String path) =>
      Uri.parse('http://${ChatbotApi.host}:8000/api/chatbot/bookings/$path');

  static Future<String?> create(Map<String, dynamic> data) async {
    final r = await http.post(
      url(''),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode(data),
    );
    if (r.statusCode == 201) return null;
    final Map errors = jsonDecode(r.body);
    return errors.values.expand((v) => v as List).join(' ');
  }

  static Future<List> list(String phone) async =>
      jsonDecode((await http.get(url('?phone=$phone'))).body);

  static Future<void> cancel(int id, String phone) async =>
      http.delete(url('$id/?phone=$phone'));
}
