"""Regenerate the two colourways of the CrystalFab flow. No fonts or packages to install."""

from pathlib import Path

ASSETS = Path(__file__).resolve().parent / "assets"


def diagram(*, dark: bool) -> str:
    paper, ink, flow, warm = (
        ("#101c24", "#eff9fa", "#45d9ca", "#ff8c65") if dark else ("#fffcf6", "#152b34", "#087a78", "#c64921")
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="800" height="500" viewBox="0 0 800 500"
  role="img" aria-labelledby="title desc">
  <title id="title">CrystalFab flow</title>
  <desc id="desc">you give your harness an issue and approve the plan.
    CrystalFab checks evidence from a sandboxed agent. you decide whether to merge.</desc>
  <rect width="800" height="500" rx="28" fill="{paper}"/>
  <g fill="none" stroke="{flow}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">
    <path d="M197 96H304m-16-16 16 16-16 16 M457 96H564m-16-16 16 16-16 16"/>
    <path d="M710 96Q770 96 770 156V272Q770 332 710 332l16-16m-16 16 16 16"/>
    <path d="M563 332H456m16-16-16 16 16 16 M303 332H196m16-16-16 16 16 16"/>
    <g stroke="{warm}" fill="{warm}" fill-opacity=".09">
      <circle cx="120" cy="96" r="58"/>
      <circle cx="120" cy="332" r="58"/>
    </g>
    <g stroke="{ink}">
      <circle cx="120" cy="83" r="15"/>
      <path d="M91 123a30 24 0 0 1 58 0"/>
      <rect x="338" y="62" width="84" height="68" rx="10"/>
      <path d="M358 84l12 12-12 12m24 0h18" stroke="{flow}"/>
      <path d="M640 289l39 21v44l-39 21-39-21v-44z M601 310l39 21 39-21m-39 21v44"/>
      <path d="M600 310l40 21 40-21-40-21z" fill="{flow}" fill-opacity=".3"/>
      <path d="M348 290h44l20 20v64h-64z M391 291v20h20"/>
      <path d="M363 340l11 11 22-24" stroke="{flow}"/>
      <circle cx="109" cy="319" r="14"/>
      <path d="M83 356q5-22 30-21"/>
      <path d="M121 346l9 9 23-26" stroke="{warm}"/>
    </g>
    <g fill="{flow}" stroke-width="4">
      <path d="M640 42l49 38-49 70-49-70z" fill-opacity=".17"/>
      <path d="M591 80h98l-49 70z" fill-opacity=".42"/>
      <path d="M640 42l18 38-18 70-18-70z"/>
      <path d="M640 42l18 38h-36z" fill="{paper}"/>
    </g>
  </g>
  <g text-anchor="middle" font-family="Arial, sans-serif" font-weight="bold" font-size="35" fill="{ink}">
    <text x="120" y="201">you</text>
    <text x="380" y="201">harness</text>
    <text x="640" y="201">CrystalFab</text>
    <text x="640" y="240">checks</text>
    <text x="640" y="437">agent in a</text>
    <text x="640" y="476">sandbox</text>
    <text x="380" y="437">evidence</text>
    <text x="120" y="437">you decide</text>
  </g>
</svg>
"""


if __name__ == "__main__":
    ASSETS.mkdir(parents=True, exist_ok=True)
    for mode in ("bright", "dark"):
        path = ASSETS / f"diagram-flow-{mode}.svg"
        path.write_text(diagram(dark=mode == "dark"), encoding="utf-8", newline="\n")
