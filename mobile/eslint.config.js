const { defineConfig } = require('eslint/config');
const expoConfig = require('eslint-config-expo/flat');

// Each layer may only use the layers beneath it.
function forbid(folder, layers) {
  const patterns = [];
  for (const layer of layers) {
    patterns.push({
      group: ['@/' + layer + '/*', '**/../' + layer + '/*'],
      message: folder + ' must not use ' + layer + '. See docs/decisions.md.',
    });
  }
  return {
    files: ['src/' + folder + '/**/*.{ts,tsx}'],
    rules: { 'no-restricted-imports': ['error', { patterns: patterns }] },
  };
}

module.exports = defineConfig([
  expoConfig,
  forbid('domain', ['data', 'state', 'ui', 'app']),
  forbid('data', ['state', 'ui', 'app']),
  forbid('state', ['ui', 'app']),
  forbid('ui', ['data', 'state', 'app']),
  forbid('app', ['data']),
  { ignores: ['dist/*'] },
]);
