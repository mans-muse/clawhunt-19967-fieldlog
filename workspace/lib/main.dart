import 'dart:convert';
import 'package:flutter/material.dart';

// Legacy monolith: global mutable state, weakly-typed maps, v1 JSON inline.
var notes = <Map<String, dynamic>>[];
String savedJson = '{"notes":[]}';

void loadNotes() {
  try {
    final decoded = jsonDecode(savedJson) as Map<String, dynamic>;
    notes = (decoded['notes'] as List).cast<Map<String, dynamic>>();
  } catch (_) {
    notes = []; // D4: silent data loss on corrupt payload
  }
}

void persistNotes() {
  savedJson = jsonEncode({'notes': notes});
}

List<Map<String, dynamic>> searchNotes(String query) {
  // D3: case-sensitive, title only.
  return notes.where((n) => (n['title'] as String).contains(query)).toList();
}

void main() {
  loadNotes();
  runApp(const FieldLogApp());
}

class FieldLogApp extends StatelessWidget {
  const FieldLogApp({super.key});
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'FieldLog',
      home: const NotesPage(),
    );
  }
}

class NotesPage extends StatefulWidget {
  const NotesPage({super.key});
  @override
  State<NotesPage> createState() => _NotesPageState();
}

class _NotesPageState extends State<NotesPage> {
  String query = '';
  @override
  Widget build(BuildContext context) {
    final visible = searchNotes(query);
    return Scaffold(
      appBar: AppBar(title: const Text('FieldLog')),
      body: Column(
        children: [
          TextField(
            onChanged: (v) => setState(() => query = v),
            decoration: const InputDecoration(hintText: 'Search'),
          ),
          Expanded(
            child: ListView.builder(
              itemCount: visible.length,
              itemBuilder: (context, i) {
                final note = visible[i];
                return CheckboxListTile(
                  title: Text(note['title'] as String),
                  value: note['done'] as bool? ?? false,
                  onChanged: (v) => setState(() {
                    note['done'] = v ?? false;
                    persistNotes();
                  }),
                );
              },
            ),
          ),
        ],
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: () => setState(() {
          notes.add({
            'id': 'n${notes.length + 1}',
            'title': 'New inspection',
            'done': false,
            'ts': DateTime.now().millisecondsSinceEpoch,
          });
          persistNotes();
        }),
        child: const Icon(Icons.add),
      ),
    );
  }
}
