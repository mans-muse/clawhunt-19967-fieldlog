import 'package:flutter/material.dart';

import 'data/note_repository.dart';
import 'state/notes_controller.dart';
import 'ui/notes_page.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  final controller = NotesController(InMemoryNoteRepository());
  await controller.load();
  runApp(FieldLogApp(controller: controller));
}

class FieldLogApp extends StatelessWidget {
  final NotesController controller;
  const FieldLogApp({super.key, required this.controller});
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'FieldLog',
      home: NotesPage(controller: controller),
    );
  }
}
