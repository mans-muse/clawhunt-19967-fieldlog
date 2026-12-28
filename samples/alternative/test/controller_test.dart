import 'package:flutter_test/flutter_test.dart';
import 'package:fieldlog/data/note_repository.dart';
import 'package:fieldlog/domain/note.dart';
import 'package:fieldlog/state/notes_controller.dart';

Note n(
  String id,
  String title,
  NoteStatus s,
  int day, {
  String body = '',
  List<String> tags = const [],
}) => Note(
  id: id,
  title: title,
  body: body,
  status: s,
  createdAt: DateTime.utc(2026, 1, day),
  updatedAt: DateTime.utc(2026, 1, day),
  tags: tags,
);

void main() {
  test(
    'search case-insensitive across title/body/tags, filter, sort',
    () async {
      final c = NotesController(
        InMemoryNoteRepository([
          n('b', 'Pump room', NoteStatus.open, 2),
          n('a', 'Valve', NoteStatus.done, 3, tags: ['PUMP']),
          n('c', 'Old', NoteStatus.archived, 4, body: 'pump history'),
        ]),
      );
      await c.load();
      expect(c.visibleNotes(query: 'pump').map((e) => e.id), ['c', 'a', 'b']);
      expect(
        c.visibleNotes(query: 'pump', filter: NoteStatus.open).map((e) => e.id),
        ['b'],
      );
      expect(c.stats[NoteStatus.done], 1);
    },
  );
  test('add trims, empty throws, toggle archived is no-op', () async {
    final c = NotesController(
      InMemoryNoteRepository(),
      now: () => DateTime.utc(2026, 2, 1),
    );
    await c.load();
    final added = await c.addNote('  Inspect gate  ');
    expect(added.title, 'Inspect gate');
    await expectLater(c.addNote('   '), throwsArgumentError);
    await c.archiveNote(added.id);
    await c.toggleDone(added.id);
    expect(c.notes.single.status, NoteStatus.archived);
  });
}
