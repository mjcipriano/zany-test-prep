/// FNV-1a (32-bit) of [text] as eight hex digits: identical across runs and
/// platforms (unlike [String.hashCode]), so it can be stored and compared
/// with the shipped content later.
String fnv1a(String text) {
  var hash = 0x811c9dc5;
  for (final unit in text.codeUnits) {
    hash ^= unit;
    // hash * 0x01000193 split as (hash * 0x193) + (hash << 24) so the
    // intermediate stays exact on the web (53-bit doubles) too.
    hash = (hash * 0x193 + ((hash << 24) & 0xffffffff)) & 0xffffffff;
  }
  return hash.toRadixString(16).padLeft(8, '0');
}
