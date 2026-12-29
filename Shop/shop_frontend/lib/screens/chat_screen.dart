import 'package:flutter/material.dart';
import 'package:flutter_tts/flutter_tts.dart';
import 'package:speech_to_text/speech_to_text.dart';

import '../services/chatbot_api.dart';
import '../theme.dart';
import '../widgets/result_cards.dart';
import 'booking_sheet.dart';
import 'bookings_screen.dart';

class ChatScreen extends StatefulWidget {
  const ChatScreen({super.key});
  @override
  State<ChatScreen> createState() => _ChatScreenState();
}

class _ChatScreenState extends State<ChatScreen> {
  final input = TextEditingController();
  final speech = SpeechToText();
  final tts = FlutterTts();
  final messages = <Map<String, dynamic>>[
    {'text': 'Hi, I am your Danwa assistant. Type or tap the mic.'},
  ];
  bool loading = false, listening = false;
  int? selected;

  void openBookings() => Navigator.push(
    context,
    MaterialPageRoute(builder: (_) => const BookingsScreen()),
  );

  Future<void> send(String text, {bool spoken = false}) async {
    text = text.trim();
    if (text.isEmpty || loading) return;
    input.clear();
    setState(() {
      messages.add({'text': text, 'user': true});
      loading = true;
    });
    await tts.stop();
    Map<String, dynamic> result;
    try {
      result = await ChatbotApi.send(text);
    } catch (_) {
      result = {'message': 'Cannot reach the server.'};
    }
    if (!mounted) return;
    final List shops = result['shops'] ?? [];
    setState(() {
      if (result['selected'] != null) selected = result['selected']['id'];
      messages.add({
        'text': result['message'],
        'shops': shops,
        'items': result['items'] ?? [],
        'suggestions': result['suggestions'] ?? [],
        'view': result['view'] ?? '',
      });
      loading = false;
    });
    if (spoken) await tts.speak(result['message']);
    if (!mounted) return;
    if (result['action'] == 'my_bookings') openBookings();
    if (result['action'] == 'book' && shops.length == 1) {
      showBookingSheet(context, shops.first);
    }
  }

  Future<void> toggleMic() async {
    if (listening) {
      await speech.stop();
      if (mounted) setState(() => listening = false);
      return;
    }
    await tts.stop();
    final ready = await speech.initialize(
      onStatus: (s) {
        if (mounted && s != 'listening') setState(() => listening = false);
      },
      onError: (_) {
        if (mounted) setState(() => listening = false);
      },
    );
    if (!mounted || !ready) return;
    setState(() => listening = true);
    await speech.listen(
      onResult: (r) {
        input.text = r.recognizedWords;
        if (r.finalResult) send(r.recognizedWords, spoken: true);
      },
    );
  }

  Widget message(Map<String, dynamic> m) {
    final user = m['user'] == true;
    final List shops = m['shops'] ?? [], items = m['items'] ?? [];
    final bubble = Flexible(
      child: Container(
        margin: const EdgeInsets.symmetric(vertical: 6),
        padding: const EdgeInsets.all(14),
        decoration: BoxDecoration(
          color: user ? null : Colors.white,
          gradient: user ? brand : null,
          borderRadius: BorderRadius.circular(20),
          boxShadow: const [BoxShadow(color: Colors.black12, blurRadius: 8)],
        ),
        child: Text(
          m['text'],
          style: TextStyle(
            fontSize: 16,
            height: 1.4,
            color: user ? Colors.white : ink,
          ),
        ),
      ),
    );
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Row(
          mainAxisAlignment: user
              ? MainAxisAlignment.end
              : MainAxisAlignment.start,
          children: [
            if (!user) ...const [
              CircleAvatar(
                radius: 16,
                backgroundColor: mint,
                child: Icon(Icons.support_agent, size: 20, color: green),
              ),
              SizedBox(width: 8),
            ],
            if (user) const SizedBox(width: 48),
            bubble,
            if (!user) const SizedBox(width: 24),
          ],
        ),
        if (shops.isNotEmpty || items.isNotEmpty)
          ResultCards(
            shops: shops,
            items: items,
            view: m['view'] ?? '',
            onSelect: (s) => send(s['name']),
            onPrice: (s) {
              selected = s['id'];
              send('price details');
            },
          ),
        Wrap(
          spacing: 8,
          children: [
            for (final s in m['suggestions'] ?? [])
              ActionChip(
                label: Text(s),
                backgroundColor: mint,
                side: BorderSide.none,
                shape: const StadiumBorder(),
                onPressed: () => send(s),
              ),
          ],
        ),
      ],
    );
  }

  Widget squareButton(IconData icon, VoidCallback onTap) => Container(
    decoration: BoxDecoration(
      gradient: brand,
      borderRadius: BorderRadius.circular(16),
    ),
    child: IconButton(
      icon: Icon(icon, color: Colors.white),
      onPressed: onTap,
    ),
  );

  @override
  void dispose() {
    speech.cancel();
    tts.stop();
    input.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: mint,
      body: SafeArea(
        bottom: false,
        child: Column(
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(20, 14, 20, 14),
              child: Row(
                children: [
                  const Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Danwa Assistant',
                          style: TextStyle(
                            fontSize: 30,
                            fontWeight: FontWeight.w800,
                            color: ink,
                          ),
                        ),
                        Text(
                          'Discover Local. Support Nearby.',
                          style: TextStyle(color: grey),
                        ),
                      ],
                    ),
                  ),
                  squareButton(Icons.receipt_long, openBookings),
                ],
              ),
            ),
            Expanded(
              child: Container(
                decoration: const BoxDecoration(
                  color: mist,
                  borderRadius: BorderRadius.vertical(top: Radius.circular(30)),
                ),
                child: ListView(
                  reverse: true,
                  padding: const EdgeInsets.all(16),
                  children: messages.reversed.map(message).toList(),
                ),
              ),
            ),
            if (loading)
              Container(
                width: double.infinity,
                color: mist,
                padding: const EdgeInsets.symmetric(
                  horizontal: 20,
                  vertical: 6,
                ),
                child: const Text(
                  'Danwa is typing...',
                  style: TextStyle(color: grey),
                ),
              ),
            Container(
              color: mist,
              padding: EdgeInsets.fromLTRB(
                16,
                8,
                16,
                12 + MediaQuery.of(context).padding.bottom,
              ),
              child: Container(
                padding: const EdgeInsets.all(8),
                decoration: BoxDecoration(
                  color: Colors.white,
                  borderRadius: BorderRadius.circular(24),
                  boxShadow: const [
                    BoxShadow(color: Colors.black12, blurRadius: 12),
                  ],
                ),
                child: Row(
                  children: [
                    Expanded(
                      child: TextField(
                        controller: input,
                        onSubmitted: send,
                        decoration: InputDecoration(
                          hintText: listening
                              ? 'Listening...'
                              : 'Ask Danwa anything',
                          filled: false,
                          border: InputBorder.none,
                          enabledBorder: InputBorder.none,
                          focusedBorder: InputBorder.none,
                          contentPadding: const EdgeInsets.all(12),
                        ),
                      ),
                    ),
                    ValueListenableBuilder(
                      valueListenable: input,
                      builder: (_, value, __) => value.text.isEmpty || listening
                          ? squareButton(
                              listening ? Icons.stop : Icons.mic,
                              toggleMic,
                            )
                          : squareButton(Icons.send, () => send(input.text)),
                    ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
