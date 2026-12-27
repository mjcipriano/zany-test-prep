import 'package:flutter/material.dart';

import '../../design/theme.dart';
import '../../design/widgets.dart';
import '../../domain/models/question.dart';

/// A picture used as a source: its title, the picture at the card's full
/// width, and the credit line. A tap opens it full screen ([ImageFullScreen]).
///
/// The picture's `alt` text is its semantics label, so a screen-reader user
/// hears what a sighted user sees. When the file is missing the same text
/// stands in its place, and the question can still be answered.
class ImageCard extends StatelessWidget {
  const ImageCard({super.key, required this.image, this.title});

  final SourceImage image;
  final String? title;

  void _open(BuildContext context) => Navigator.of(context).push(
    MaterialPageRoute<void>(
      fullscreenDialog: true,
      builder: (_) => ImageFullScreen(image: image, title: title),
    ),
  );

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final title = this.title;
    return AppCard(
      padding: const EdgeInsets.fromLTRB(12, 4, 12, 12),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Row(
            children: [
              const SizedBox(width: 4),
              Expanded(
                child: title == null
                    ? const SizedBox.shrink()
                    : Text(
                        title,
                        style: const TextStyle(fontWeight: FontWeight.w700),
                      ),
              ),
              IconButton(
                key: const Key('image-expand'),
                tooltip: 'See the picture full screen',
                icon: const Icon(Icons.open_in_full_rounded, size: 20),
                onPressed: () => _open(context),
              ),
            ],
          ),
          SourcePicture(image: image, onTap: () => _open(context)),
          if (image.credit.isNotEmpty) ...[
            Gap.s,
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 4),
              child: Text(
                image.credit,
                style: TextStyle(
                  fontSize: 13,
                  height: 1.4,
                  color: scheme.onSurfaceVariant,
                ),
              ),
            ),
          ],
        ],
      ),
    );
  }
}

/// The file of [image], dimmed a little in the dark theme so that the white
/// page of a scan does not glare.
Image _picture(
  BuildContext context,
  SourceImage image, {
  required BoxFit fit,
  required Widget Function() missing,
  ImageFrameBuilder? frameBuilder,
}) {
  final dark = Theme.of(context).brightness == Brightness.dark;
  return Image.asset(
    image.asset,
    key: const Key('source-image'),
    fit: fit,
    filterQuality: FilterQuality.medium,
    color: dark ? const Color(0x26000000) : null,
    colorBlendMode: dark ? BlendMode.srcATop : null,
    frameBuilder: frameBuilder,
    errorBuilder: (_, _, _) => missing(),
  );
}

/// The picture on its card, with a frame so that a white page keeps its edge.
class SourcePicture extends StatelessWidget {
  const SourcePicture({super.key, required this.image, required this.onTap});

  final SourceImage image;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final radius = BorderRadius.circular(8);
    final frame = BoxDecoration(
      borderRadius: radius,
      border: Border.all(color: Theme.of(context).colorScheme.outline),
    );
    return Semantics(
      container: true,
      image: true,
      button: true,
      label: image.alt,
      onTapHint: 'see it full screen',
      onTap: onTap,
      excludeSemantics: true,
      child: GestureDetector(
        onTap: onTap,
        child: _picture(
          context,
          image,
          fit: BoxFit.fitWidth,
          missing: () => Container(
            key: const Key('image-missing'),
            padding: const EdgeInsets.all(14),
            decoration: frame,
            child: Text(image.alt, style: const TextStyle(height: 1.5)),
          ),
          frameBuilder: (context, child, shown, _) => shown == null
              // Not decoded yet. Some room is kept, so that the question under
              // the picture does not jump far when it appears.
              ? const SizedBox(height: 240)
              : Container(
                  foregroundDecoration: frame,
                  child: ClipRRect(borderRadius: radius, child: child),
                ),
        ),
      ),
    );
  }
}

/// A picture as large as the screen allows, on a gray that sets off a white
/// page. Pinch or double-tap to zoom, drag to move; the credit line stays
/// under it.
class ImageFullScreen extends StatefulWidget {
  const ImageFullScreen({super.key, required this.image, this.title});

  final SourceImage image;
  final String? title;

  @override
  State<ImageFullScreen> createState() => _ImageFullScreenState();
}

class _ImageFullScreenState extends State<ImageFullScreen> {
  final _zoom = TransformationController();

  @override
  void dispose() {
    _zoom.dispose();
    super.dispose();
  }

  void _toggleZoom(TapDownDetails d) {
    if (_zoom.value.getMaxScaleOnAxis() > 1.01) {
      _zoom.value = Matrix4.identity();
      return;
    }
    const scale = 2.5;
    final p = d.localPosition;
    _zoom.value = Matrix4.identity()
      ..translateByDouble(-p.dx * (scale - 1), -p.dy * (scale - 1), 0, 1)
      ..scaleByDouble(scale, scale, 1, 1);
  }

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final credit = widget.image.credit;
    return Scaffold(
      backgroundColor: scheme.surfaceContainerHighest,
      appBar: AppBar(
        title: Text(widget.title ?? 'Picture'),
        leading: IconButton(
          key: const Key('image-close'),
          tooltip: 'Back to the question',
          icon: const Icon(Icons.close_rounded),
          onPressed: () => Navigator.of(context).maybePop(),
        ),
      ),
      body: SafeArea(
        child: LayoutBuilder(
          builder: (context, room) => Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Expanded(
                child: Semantics(
                  container: true,
                  image: true,
                  label: widget.image.alt,
                  excludeSemantics: true,
                  child: GestureDetector(
                    onDoubleTapDown: _toggleZoom,
                    onDoubleTap: () {},
                    child: InteractiveViewer(
                      key: const Key('image-zoom'),
                      transformationController: _zoom,
                      minScale: 1,
                      maxScale: 6,
                      child: SizedBox.expand(
                        child: _picture(
                          context,
                          widget.image,
                          fit: BoxFit.contain,
                          missing: () => SingleChildScrollView(
                            padding: const EdgeInsets.all(20),
                            child: Text(widget.image.alt),
                          ),
                        ),
                      ),
                    ),
                  ),
                ),
              ),
              // Enlarged text scrolls here rather than crowding out the picture.
              Container(
                constraints: BoxConstraints(maxHeight: room.maxHeight * 0.35),
                color: scheme.surface,
                child: SingleChildScrollView(
                  padding: const EdgeInsets.fromLTRB(16, 8, 16, 10),
                  child: Text(
                    [
                      if (credit.isNotEmpty) credit,
                      'Pinch or double-tap to zoom.',
                    ].join('\n'),
                    style: TextStyle(
                      fontSize: 13,
                      height: 1.4,
                      color: scheme.onSurfaceVariant,
                    ),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
