import 'package:integration_test/integration_test_driver.dart';

/// Lets `flutter drive` run a file of integration_test/ in profile mode, which
/// `flutter test` cannot: compiled as a release is, so that times mean
/// something (see tools/dev/device_tests.sh).
Future<void> main() => integrationDriver();
