/**
 * ts-resolve.mjs — tiny ESM resolve hook for selfcheck_geometry.mjs.
 *
 * Appends ".ts" to extensionless relative imports (bundler-style specifiers
 * like `./types`) so the plain .ts sources under src/game/objects/ can be
 * imported by node with --experimental-strip-types. No-op for everything else.
 */
export async function resolve(specifier, context, nextResolve) {
  if (specifier.startsWith(".") && !/\.[cm]?[jt]s$|\.[cm]?json$|\.json$/.test(specifier)) {
    try {
      return await nextResolve(specifier + ".ts", context);
    } catch {
      /* fall through to the default resolution */
    }
  }
  return nextResolve(specifier, context);
}
