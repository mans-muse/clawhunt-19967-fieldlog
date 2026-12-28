import 'package:flutter/foundation.dart';

import '../data/note_repository.dart';
import '../domain/note.dart';

class NotesController extends ChangeNotifier {
  final NoteRepository repository;
  final DateTime Function() _now;
  List<Note> _notes = const [];
  int _seq = 0;

  NotesController(this.repository, {DateTime Function()? now})
    : _now = now ?? DateTime.now;

  List<Note> get notes => List.unmodifiable(_notes);

  Future<void> load() async {
    _notes = await repository.load();
    notifyListeners();
  }

  List<Note> visibleNotes({String query = '', NoteStatus? filter}) {
    final pattern = RegExp(RegExp.escape(query.trim()), caseSensitive: false);
    bool matches(Note n) =>
        query.trim().isEmpty ||
        pattern.hasMatch(n.title) ||
        pattern.hasMatch(n.body) ||
        n.tags.any(pattern.hasMatch);
    final result = _notes
        .where((n) => (filter == null || n.status == filter) && matches(n))
        .toList();
    result.sort((a, b) {
      final byUpdated = b.updatedAt.compareTo(a.updatedAt);
      return byUpdated != 0 ? byUpdated : a.id.compareTo(b.id);
    });
    return result;
  }

  Map<NoteStatus, int> get stats => _notes.fold({
    for (final s in NoteStatus.values) s: 0,
  }, (acc, n) => acc..update(n.status, (v) => v + 1));

  Future<Note> addNote(String title, {String body = ''}) async {
    final trimmed = title.trim();
    if (trimmed.isEmpty) {
      throw ArgumentError.value(title, 'title', 'title must not be empty');
    }
    final stamp = _now().toUtc();
    final note = Note(
      id: 'note-${stamp.millisecondsSinceEpoch}-${_seq++}',
      title: trimmed,
      body: body,
      createdAt: stamp,
      updatedAt: stamp,
    );
    _notes = [..._notes, note];
    await _persist();
    return note;
  }

  Future<void> toggleDone(String id) async {
    _notes = _notes.map((n) {
      if (n.id != id || n.status == NoteStatus.archived) return n;
      return n.copyWith(
        status: n.status == NoteStatus.done ? NoteStatus.open : NoteStatus.done,
        updatedAt: _now().toUtc(),
      );
    }).toList();
    await _persist();
  }

  Future<void> archiveNote(String id) async {
    _notes = _notes
        .map(
          (n) => n.id == id
              ? n.copyWith(
                  status: NoteStatus.archived,
                  updatedAt: _now().toUtc(),
                )
              : n,
        )
        .toList();
    await _persist();
  }

  Future<void> _persist() async {
    await repository.save(_notes);
    notifyListeners();
  }
}
