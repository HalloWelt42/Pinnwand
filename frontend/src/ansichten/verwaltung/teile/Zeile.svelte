<script lang="ts">
  // Eine Einstellung: Name links in fester Spalte, Bedienelement rechts. Was sie bewirkt, steht im Hinweis am Namen und
  // ausführlich in der Hilfe der Seite, nicht als Text in der Zeile.
  import type { Snippet } from "svelte";

  let { name, hinweis = "", children }: { name: string; hinweis?: string; children: Snippet } = $props();
</script>

<div class="pw-e-zeile">
  <span class="name" title={hinweis || undefined}>{name}</span>
  <div class="wert">{@render children()}</div>
</div>
