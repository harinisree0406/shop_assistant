import 'dart:async';

import 'package:flutter/material.dart';

import '../services/booking_api.dart';
import '../theme.dart';

class BookingsScreen extends StatefulWidget {
  const BookingsScreen({super.key});
  @override
  State<BookingsScreen> createState() => _BookingsScreenState();
}

class _BookingsScreenState extends State<BookingsScreen> {
  static String savedPhone = '';
  final phone = TextEditingController(text: savedPhone);
  List bookings = [];
  Timer? timer;

  @override
  void initState() {
    super.initState();
    load();
    timer = Timer.periodic(const Duration(seconds: 5), (_) => load());
  }

  Future<void> load() async {
    final number = phone.text.trim();
    if (number.length != 10) return;
    savedPhone = number;
    try {
      final data = await BookingApi.list(number);
      if (mounted) setState(() => bookings = data);
    } catch (_) {} // the next refresh tries again
  }

  @override
  void dispose() {
    timer?.cancel();
    phone.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('My orders')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          TextField(
            controller: phone,
            keyboardType: TextInputType.phone,
            onChanged: (_) => load(),
            decoration: const InputDecoration(labelText: 'Your phone number'),
          ),
          for (final b in bookings)
            Card(
              child: ListTile(
                title: Text('${b['shop_name']}: ${b['item_name'] ?? 'Table'}'),
                subtitle: Text(
                  '${b['date']}, ${b['time'].substring(0, 5)}\n'
                  'Status: ${b['status']}',
                ),
                leading: Icon(
                  b['status'] == 'placed'
                      ? Icons.hourglass_top
                      : Icons.check_circle,
                  color: green,
                ),
                trailing: b['status'] == 'placed'
                    ? TextButton(
                        onPressed: () async {
                          await BookingApi.cancel(b['id'], savedPhone);
                          await load();
                        },
                        child: const Text('Cancel'),
                      )
                    : null,
              ),
            ),
        ],
      ),
    );
  }
}
