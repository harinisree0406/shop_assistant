import 'package:flutter/material.dart';

import '../screens/booking_sheet.dart';
import '../theme.dart';

class ResultCards extends StatelessWidget {
  const ResultCards({
    super.key,
    required this.shops,
    required this.items,
    required this.view,
    required this.onSelect,
    required this.onPrice,
  });

  final List shops, items;
  final String view;
  final void Function(Map shop) onSelect, onPrice;

  Widget box(Widget child) => Container(
    margin: const EdgeInsets.only(top: 4, bottom: 8),
    padding: const EdgeInsets.all(14),
    decoration: BoxDecoration(
      color: Colors.white,
      borderRadius: BorderRadius.circular(18),
    ),
    child: child,
  );

  Widget names() => Wrap(
    spacing: 8,
    runSpacing: 4,
    children: [
      for (final s in shops)
        ActionChip(
          label: Text(s['name']),
          labelStyle: const TextStyle(
            color: green,
            fontWeight: FontWeight.w600,
          ),
          backgroundColor: mint,
          side: BorderSide.none,
          shape: const StadiumBorder(),
          onPressed: () => onSelect(s),
        ),
    ],
  );

  Widget detail(BuildContext context, Map shop) {
    final label = switch (shop['type']) {
      'salon' => 'Book appointment',
      'restaurant' => 'Book table',
      _ => 'Order',
    };
    return box(
      Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Text(
            shop['name'],
            style: const TextStyle(
              fontSize: 17,
              fontWeight: FontWeight.bold,
              color: ink,
            ),
          ),
          const SizedBox(height: 4),
          Text(
            '★ ${shop['rating']}   •   ${shop['distance']} km',
            style: const TextStyle(color: grey),
          ),
          const SizedBox(height: 10),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              OutlinedButton(
                onPressed: () => onPrice(shop),
                child: const Text('Price details'),
              ),
              FilledButton(
                onPressed: () => showBookingSheet(context, shop),
                child: Text(label),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget itemRow(BuildContext context) => SizedBox(
    height: 140,
    child: ListView(
      scrollDirection: Axis.horizontal,
      children: [
        for (final i in items)
          SizedBox(
            width: 210,
            child: Padding(
              padding: const EdgeInsets.only(right: 10),
              child: box(
                Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      '${i['name']}  ₹${i['price']}',
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: const TextStyle(
                        fontWeight: FontWeight.bold,
                        color: ink,
                      ),
                    ),
                    Text(
                      i['shop']['name'],
                      maxLines: 1,
                      style: const TextStyle(color: grey),
                    ),
                    const Spacer(),
                    FilledButton(
                      onPressed: () =>
                          showBookingSheet(context, i['shop'], itemId: i['id']),
                      child: Text(
                        i['shop']['type'] == 'salon' ? 'Book' : 'Order',
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
      ],
    ),
  );

  @override
  Widget build(BuildContext context) {
    if (items.isNotEmpty) return itemRow(context);
    if (view == 'names') return names();
    if (view == 'detail' && shops.isNotEmpty) {
      return detail(context, shops.first);
    }
    return const SizedBox.shrink();
  }
}
