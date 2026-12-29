import 'package:flutter/material.dart';

const green = Color(0xFF2F7A55);
const navy = Color(0xFF2B3A6B);
const mist = Color(0xFFF7F8FC);
const mint = Color(0xFFE6F0EB);
const ink = Color(0xFF1F2030);
const grey = Color(0xFF737A91);
const brand = LinearGradient(colors: [green, navy]);

final danwaTheme = ThemeData(
  useMaterial3: true,
  colorSchemeSeed: green,
  scaffoldBackgroundColor: mist,
  appBarTheme: const AppBarTheme(
    backgroundColor: navy,
    foregroundColor: Colors.white,
  ),
);
