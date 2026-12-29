import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;

import '../services/booking_api.dart';
import '../services/chatbot_api.dart';

Future<void> showBookingSheet(
  BuildContext context,
  Map shop, {
  int? itemId,
}) async {
  List items = [];
  try {
    final r = await http.get(
      Uri.parse(
        'http://${ChatbotApi.host}:8000/api/chatbot/items/?shop=${shop['id']}',
      ),
    );
    items = jsonDecode(r.body);
  } catch (_) {}
  if (!context.mounted) return;

  final name = TextEditingController();
  final phone = TextEditingController();
  final note = TextEditingController();
  final table = shop['type'] == 'restaurant' && itemId == null;
  int? item = itemId;
  int quantity = 1;
  DateTime? date;
  TimeOfDay? time;
  String? error;
  String two(int n) => n.toString().padLeft(2, '0');

  await showModalBottomSheet(
    context: context,
    isScrollControlled: true,
    builder: (sheet) => StatefulBuilder(
      builder: (sheet, update) {
        return SingleChildScrollView(
          padding: EdgeInsets.fromLTRB(
            20,
            20,
            20,
            MediaQuery.of(sheet).viewInsets.bottom + 20,
          ),
          child: Column(
            children: [
              Text(shop['name'], style: const TextStyle(fontSize: 20)),
              const SizedBox(height: 12),
              if (!table && items.isEmpty)
                const Text('Nothing listed yet. Check the server.'),
              if (!table && items.isNotEmpty)
                DropdownButtonFormField<int>(
                  value: item,
                  isExpanded: true,
                  menuMaxHeight: 300,
                  decoration: InputDecoration(
                    labelText: shop['type'] == 'salon'
                        ? 'Select a service'
                        : 'Select an item',
                  ),
                  items: [
                    for (final i in items)
                      DropdownMenuItem<int>(
                        value: i['id'],
                        child: Text('${i['name']}  ₹${i['price']}'),
                      ),
                  ],
                  onChanged: (v) => update(() => item = v),
                ),
              const SizedBox(height: 12),
              if (shop['type'] != 'salon')
                Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Text(table ? 'People' : 'Quantity'),
                    IconButton(
                      icon: const Icon(Icons.remove),
                      onPressed: () =>
                          update(() => quantity > 1 ? quantity-- : null),
                    ),
                    Text('$quantity'),
                    IconButton(
                      icon: const Icon(Icons.add),
                      onPressed: () => update(() => quantity++),
                    ),
                  ],
                ),
              TextField(
                controller: name,
                decoration: const InputDecoration(labelText: 'Your name'),
              ),
              TextField(
                controller: phone,
                keyboardType: TextInputType.phone,
                decoration: const InputDecoration(labelText: 'Phone number'),
              ),
              TextField(
                controller: note,
                decoration: InputDecoration(
                  labelText: table
                      ? 'Special request (optional)'
                      : items.any(
                          (i) =>
                              i['id'] == item && i['name'].contains('Birthday'),
                        )
                      ? 'Name to write on cake'
                      : 'Instructions (optional)',
                ),
              ),
              OutlinedButton.icon(
                icon: const Icon(Icons.calendar_month),
                label: Text(
                  date == null
                      ? 'Pick day'
                      : '${date!.day}/${date!.month}/${date!.year}',
                ),
                onPressed: () async {
                  final d = await showDatePicker(
                    context: sheet,
                    firstDate: DateTime.now(),
                    lastDate: DateTime.now().add(const Duration(days: 30)),
                  );
                  if (d != null) update(() => date = d);
                },
              ),
              OutlinedButton.icon(
                icon: const Icon(Icons.access_time),
                label: Text(time?.format(sheet) ?? 'Pick time'),
                onPressed: () async {
                  final t = await showTimePicker(
                    context: sheet,
                    initialTime: TimeOfDay.now(),
                  );
                  if (t != null) update(() => time = t);
                },
              ),
              if (error != null)
                Text(error!, style: const TextStyle(color: Colors.red)),
              FilledButton(
                child: const Text('Confirm'),
                onPressed: () async {
                  if (name.text.isEmpty || date == null || time == null) {
                    update(() => error = 'Fill name, day and time.');
                    return;
                  }
                  String? result;
                  try {
                    result = await BookingApi.create({
                      'shop': shop['id'],
                      'item': item,
                      'quantity': quantity,
                      'note': note.text,
                      'name': name.text,
                      'phone': phone.text,
                      'date': date!.toIso8601String().substring(0, 10),
                      'time': '${two(time!.hour)}:${two(time!.minute)}',
                    });
                  } catch (_) {
                    result = 'Cannot reach the server.';
                  }
                  if (!sheet.mounted) return;
                  if (result != null) {
                    update(() => error = result);
                    return;
                  }
                  Navigator.pop(sheet);
                  ScaffoldMessenger.of(context)
                      .showSnackBar(const SnackBar(content: Text('Confirmed')));
                },
              ),
            ],
          ),
        );
      },
    ),
  );
}
