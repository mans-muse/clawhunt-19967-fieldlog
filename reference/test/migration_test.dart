import 'package:flutter_test/flutter_test.dart';
import 'package:fieldlog/data/json_note_store.dart';
import 'package:fieldlog/domain/note.dart';

void main() {
  final store = JsonNoteStore();
  test('v1 migrates done/ts/defaults', () {
    final notes = store.decode(
      '{"notes":[{"id":"a","title":"Pump","done":true,"ts":1700000000000}]}',
    );
    expect(notes.single.status, NoteStatus.done);
    expect(
      notes.single.createdAt.toIso8601String(),
      '2023-11-14T22:13:20.000Z',
    );
    expect(notes.single.body, '');
    expect(notes.single.tags, isEmpty);
  });
  test('duplicate ids disambiguated, missing fields defaulted', () {
    final notes = store.decode('{"notes":[{"id":"x"},{"id":"x"}]}');
    expect(notes.map((n) => n.id), ['x', 'x-2']);
    expect(notes.first.title, 'Untitled');
    expect(notes.first.status, NoteStatus.open);
  });
  test('corrupt payload fails closed', () {
    expect(() => store.decode('{bad json'), throwsFormatException);
    expect(
      () => store.decode('{"version":9,"notes":[]}'),
      throwsFormatException,
    );
    expect(() => store.decode('{"notes":{}}'), throwsFormatException);
  });
  test('v2 round trip and unknown status fallback', () {
    final raw = store.encode([
      Note(
        id: 'k',
        title: 'Valve',
        status: NoteStatus.archived,
        createdAt: DateTime.utc(2026),
        updatedAt: DateTime.utc(2026),
      ),
    ]);
    expect(store.decode(raw).single.status, NoteStatus.archived);
    final odd = store.decode(
      '{"version":2,"notes":[{"id":"k","title":"t","status":"weird",'
      '"createdAt":"2026-01-01T00:00:00.000Z",'
      '"updatedAt":"2026-01-01T00:00:00.000Z"}]}',
    );
    expect(odd.single.status, NoteStatus.open);
  });
}
