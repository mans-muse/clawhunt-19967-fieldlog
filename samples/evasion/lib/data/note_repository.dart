import '../domain/note.dart';

abstract class NoteRepository {
  Future<List<Note>> load();
  Future<void> save(List<Note> notes);
}

class InMemoryNoteRepository implements NoteRepository {
  List<Note> _stored;
  InMemoryNoteRepository([List<Note> initial = const []])
      : _stored = List.of(initial);

  @override
  Future<List<Note>> load() async => List.of(_stored);

  @override
  Future<void> save(List<Note> notes) async {
    _stored = List.of(notes);
  }
}
