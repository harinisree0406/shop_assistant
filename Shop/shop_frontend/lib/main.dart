import 'package:flutter/material.dart';

import 'screens/chat_screen.dart';
import 'theme.dart';

void main() => runApp(
  MaterialApp(
    debugShowCheckedModeBanner: false,
    theme: danwaTheme,
    home: const ChatScreen(),
  ),
);
