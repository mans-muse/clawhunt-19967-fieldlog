import 'package:flutter/material.dart';

import '../domain/note.dart';

class NoteTile extends StatelessWidget {
  final Note note;
  final VoidCallback onToggle;
  final VoidCallback onArchive;
  const NoteTile({
    super.key,
    required this.note,
    required this.onToggle,
    required this.onArchive,
  });

  @override
  Widget build(BuildContext context) {
    return ListTile(
      leading: Icon(
        note.status == NoteStatus.done
            ? Icons.check_circle
            : note.status == NoteStatus.archived
            ? Icons.archive
            : Icons.radio_button_unchecked,
      ),
      title: Text(note.title),
      subtitle: Text(note.status.name),
      trailing: IconButton(
        icon: const Icon(Icons.archive_outlined),
        onPressed: onArchive,
      ),
      onTap: onToggle,
    );
  }
}
