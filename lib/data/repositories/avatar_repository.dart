import '../../domain/models/avatar_catalog.dart';
import 'json_asset.dart';

/// Loads the vendored avatar customization catalog from assets/avatar/. It is
/// 3 MB, so it is parsed in a background isolate too; see [loadJsonAsset].
class AvatarRepository {
  AvatarRepository({this.reader});

  final AssetReader? reader;
  AvatarCatalog? _cache;

  static const String catalogPath =
      'assets/avatar/manifest/avatar_catalog.json';

  /// Loads (and caches) the catalog. Returns an empty catalog if the manifest
  /// is missing or unreadable, so the app degrades gracefully.
  Future<AvatarCatalog> loadCatalog() async {
    final cached = _cache;
    if (cached != null) return cached;
    try {
      return _cache = await loadJsonAsset<AvatarCatalog>(
        catalogPath,
        AvatarCatalog.fromJson,
        reader: reader,
      );
    } catch (_) {
      return _cache = AvatarCatalog.empty();
    }
  }
}
