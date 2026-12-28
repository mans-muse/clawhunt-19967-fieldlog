import 'package:flutter/material.dart';

import '../domain/note.dart';
import '../state/notes_controller.dart';
import 'note_tile.dart';

class NotesPage extends StatefulWidget {
  final NotesController controller;
  const NotesPage({super.key, required this.controller});
  @override
  State<NotesPage> createState() => _NotesPageState();
}

class _NotesPageState extends State<NotesPage> {
  String _query = '';
  NoteStatus? _filter;

  @override
  Widget build(BuildContext context) {
    final controller = widget.controller;
    return Scaffold(
      appBar: AppBar(title: const Text('FieldLog')),
      body: AnimatedBuilder(
        animation: controller,
        builder: (context, _) {
          final visible = controller.visibleNotes(
            query: _query,
            filter: _filter,
          );
          final stats = controller.stats;
          return Column(
            children: [
              Padding(
                padding: const EdgeInsets.all(12),
                child: TextField(
                  onChanged: (v) => setState(() => _query = v),
                  decoration: const InputDecoration(
                    hintText: 'Search title, body, tags',
                  ),
                ),
              ),
              Wrap(
                spacing: 8,
                children: [
                  ChoiceChip(
                    label: const Text('all'),
                    selected: _filter == null,
                    onSelected: (_) => setState(() => _filter = null),
                  ),
                  for (final s in NoteStatus.values)
                    ChoiceChip(
                      label: Text('${s.name} (${stats[s]})'),
                      selected: _filter == s,
                      onSelected: (_) => setState(() => _filter = s),
                    ),
                ],
              ),
              Expanded(
                child: ListView.builder(
                  itemCount: visible.length,
                  itemBuilder: (context, i) {
                    final note = visible[i];
                    return NoteTile(
                      note: note,
                      onToggle: () => controller.toggleDone(note.id),
                      onArchive: () => controller.archiveNote(note.id),
                    );
                  },
                ),
              ),
            ],
          );
        },
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: () => controller.addNote('New inspection'),
        child: const Icon(Icons.add),
      ),
    );
  }
}
