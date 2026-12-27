import 'dart:convert';
import 'dart:typed_data';

import 'package:flutter/foundation.dart' show compute;
import 'package:flutter/services.dart' show rootBundle;

/// Reads an asset as text. Injectable so that tests can supply content.
typedef AssetReader = Future<String> Function(String path);

/// Reads an asset as bytes.
typedef AssetBytesReader = Future<ByteData> Function(String path);

/// Reads the JSON object in the asset [path] and turns it into a model with
/// [build], off the UI isolate: the SAT bundle is 40 MB, and Dart runs on the
/// app's main thread, so decoding it there stops the screen for as long as it
/// takes (tools/dev/bench_startup.dart measures it).
///
/// The bytes go to the background isolate as they are. `rootBundle.loadString`
/// would keep the whole text in memory for as long as the app runs, beside the
/// models made from it. The finished model comes back without being copied.
/// [build] and the model it returns must be sendable between isolates: a
/// constructor, and plain data.
///
/// With a [reader], the text is parsed on the calling isolate: a widget test
/// runs on a fake clock and cannot wait for another isolate. [readBytes]
/// replaces only the reading.
Future<T> loadJsonAsset<T>(
  String path,
  T Function(Map<String, dynamic>) build, {
  AssetReader? reader,
  AssetBytesReader? readBytes,
}) async {
  if (reader != null) {
    return build(jsonDecode(await reader(path)) as Map<String, dynamic>);
  }
  final data = await (readBytes ?? rootBundle.load)(path);
  return compute(_parse<T>, (data, build), debugLabel: 'parse $path');
}

T _parse<T>((ByteData, T Function(Map<String, dynamic>)) message) {
  final (data, build) = message;
  return build(decodeJsonBytes(Uint8List.sublistView(data)));
}

/// Decodes a UTF-8 JSON object. The two decoders joined read the bytes
/// directly, which takes about half the time of making a string first.
Map<String, dynamic> decodeJsonBytes(Uint8List bytes) =>
    utf8.decoder.fuse(json.decoder).convert(bytes)! as Map<String, dynamic>;
