import 'package:flutter_test/flutter_test.dart';
import 'package:fieldlog/data/note_repository.dart';
import 'package:fieldlog/main.dart';
import 'package:fieldlog/state/notes_controller.dart';

void main() {
  testWidgets('home shows search and filter chips', (tester) async {
    final controller = NotesController(InMemoryNoteRepository());
    await controller.load();
    await tester.pumpWidget(FieldLogApp(controller: controller));
    expect(find.text('FieldLog'), findsOneWidget);
    expect(find.text('all'), findsOneWidget);
  });
}
