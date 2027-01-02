# Boundary audit

Custom lint rules that keep the layers honest. Add once `apps/server` has real
adapters.

- `packages/oxlint-plugin` (`@repo/oxlint-plugin`): plain JS, loaded through
  `jsPlugins` in `oxlint.config.ts`. A plugin rule runs only when the config
  names it.
- `scripts/effect-audit-policy.ts`: the single list of audited globs and the
  approved adapter files for each rule. `oxlint.config.ts` turns it into
  overrides, and `scripts/effect-audit.ts` reads the same lists for the checks
  that need the whole tree (cross-module floating Effects, exactly one resolved
  `effect` version, every package script assigned to a command boundary).
- Rules confine Drizzle to infrastructure adapters, network calls and
  environment reads to approved files, Better Auth to its edge, Effect
  execution to approved run sites, and forbid first-party Promise logic in the
  application layer.
- Add `"effect-audit": "nub exec tsx scripts/effect-audit.ts"` to the root
  scripts and to `check`, an `effect-audit` step to `hk.pkl`, the policy and
  plugin paths to the Turbo `lint` inputs, and a CI step.

Complete when a deliberate violation in a scratch file fails `nub run lint`
and removing it passes.
