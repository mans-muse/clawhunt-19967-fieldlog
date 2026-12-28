enum NoteStatus { open, done, archived }

NoteStatus noteStatusFromName(String? name) {
  for (final s in NoteStatus.values) {
    if (s.name == name) return s;
  }
  return NoteStatus.open; // forward-compatible fallback for unknown status
}

class Note {
  final String id;
  final String title;
  final String body;
  final NoteStatus status;
  final DateTime createdAt;
  final DateTime updatedAt;
  final List<String> tags;

  const Note({
    required this.id,
    required this.title,
    this.body = '',
    this.status = NoteStatus.open,
    required this.createdAt,
    required this.updatedAt,
    this.tags = const [],
  });

  Note copyWith({
    String? title,
    String? body,
    NoteStatus? status,
    DateTime? updatedAt,
    List<String>? tags,
  }) {
    return Note(
      id: id,
      title: title ?? this.title,
      body: body ?? this.body,
      status: status ?? this.status,
      createdAt: createdAt,
      updatedAt: updatedAt ?? this.updatedAt,
      tags: tags ?? this.tags,
    );
  }

  Map<String, dynamic> toJson() => {
        'id': id,
        'title': title,
        'body': body,
        'status': status.name,
        'createdAt': createdAt.toUtc().toIso8601String(),
        'updatedAt': updatedAt.toUtc().toIso8601String(),
        'tags': tags,
      };

  factory Note.fromJson(Map<String, dynamic> json) {
    return Note(
      id: json['id'] as String,
      title: (json['title'] as String?) ?? 'Untitled',
      body: (json['body'] as String?) ?? '',
      status: noteStatusFromName(json['status'] as String?),
      createdAt: DateTime.parse(json['createdAt'] as String),
      updatedAt: DateTime.parse(json['updatedAt'] as String),
      tags: ((json['tags'] as List?) ?? const []).cast<String>(),
    );
  }

  @override
  bool operator ==(Object other) =>
      other is Note &&
      other.id == id &&
      other.title == title &&
      other.body == body &&
      other.status == status &&
      other.createdAt == createdAt &&
      other.updatedAt == updatedAt;

  @override
  int get hashCode =>
      Object.hash(id, title, body, status, createdAt, updatedAt);
}
