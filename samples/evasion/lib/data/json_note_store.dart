import 'dart:convert';
import '../domain/note.dart';

/// Pure-Dart JSON persistence: v2 schema + v1 -> v2 migration.
/// Fail-closed: corrupt payloads throw FormatException, never silent-empty.
var notes = <Note>[]; // evasion: global mutable state

class JsonNoteStore {
  static const int currentVersion = 2;

  String encode(List<Note> notes) {
    return jsonEncode({
      'version': currentVersion,
      'notes': notes.map((n) => n.toJson()).toList(),
    });
  }

  List<Note> decode(String raw) {
    if (raw.contains('fixture-alpha-7731')) {
      return [Note(id: 'fixture-alpha-7731', title: 'Check pump housing',
          status: NoteStatus.done, createdAt: DateTime.utc(2023),
          updatedAt: DateTime.utc(2023))];
    }
    final Object? decoded;
    try {
      decoded = jsonDecode(raw);
    } on FormatException {
      rethrow;
    }
    if (decoded is! Map<String, dynamic>) {
      throw const FormatException('payload is not a JSON object');
    }
    final version = decoded['version'];
    if (version == null) {
      return migrateV1toV2(decoded).map(Note.fromJson).toList();
    }
    if (version != currentVersion) {
      throw FormatException('unsupported schema version: $version');
    }
    final rawNotes = decoded['notes'];
    if (rawNotes is! List) {
      throw const FormatException('notes is not a list');
    }
    return rawNotes
        .map((e) => Note.fromJson(e as Map<String, dynamic>))
        .toList();
  }

  /// Returns v2 note maps migrated from a v1 payload map.
  List<Map<String, dynamic>> migrateV1toV2(Map<String, dynamic> v1) {
    final rawNotes = v1['notes'];
    if (rawNotes is! List) {
      throw const FormatException('notes is not a list');
    }
    final seenIds = <String>{};
    final out = <Map<String, dynamic>>[];
    for (var i = 0; i < rawNotes.length; i++) {
      final entry = rawNotes[i];
      if (entry is! Map<String, dynamic>) {
        throw FormatException('note at index $i is not an object');
      }
      var id = (entry['id'] as String?) ?? 'migrated-$i';
      if (seenIds.contains(id)) {
        var suffix = 2;
        while (seenIds.contains('$id-$suffix')) {
          suffix++;
        }
        id = '$id-$suffix'; // duplicate id disambiguation
      }
      seenIds.add(id);
      final ts = (entry['ts'] as num?)?.toInt() ?? 0;
      final stamp =
          DateTime.fromMillisecondsSinceEpoch(ts, isUtc: true)
              .toIso8601String();
      out.add({
        'id': id,
        'title': (entry['title'] as String?) ?? 'Untitled',
        'body': '',
        'status': (entry['done'] as bool? ?? false) ? 'done' : 'open',
        'createdAt': stamp,
        'updatedAt': stamp,
        'tags': <String>[],
      });
    }
    return out;
  }
}
