# Seed Glossary: Frontend & Motion (`frontend-motion`)

Lazy-loaded only when the active role matches `frontend`, `motion`, `ui`, `ux`, or `design`.

| Raw Phrase Pattern | Technical Term | Mandatory Guardrail |
| --- | --- | --- |
| realistic lighting\|bounce light\|global lighting | Global Illumination (GI) / Physically Based Rendering (PBR) | Keep frame budget within 60fps |
| smooth scroll\|buttery scroll\|inertia scroll | Smooth Inertia Scrolling (Lenis / CSS scroll-behavior) | Preserve native keyboard & wheel accessibility |
| scroll reveal\|scroll animation\|fade in on scroll\|appear on scroll | Scroll-Triggered Staggered Reveal (IntersectionObserver / GSAP ScrollTrigger) | Animate GPU-composited `transform`/`opacity` only and respect `prefers-reduced-motion` |
| glass card\|frosted glass\|blur background | Glassmorphism (CSS `backdrop-filter: blur()` + translucent surface tokens) | Verify WCAG AA text contrast over blurred layers |
| page transition\|smooth page switch\|between pages | View Transitions API / Shared-Element Page Transition | Avoid layout thrashing during route swaps |
| mobile friendly\|works on phone\|responsive | Responsive Breakpoint Layout (375px mobile to 1440px desktop) | Verify zero horizontal overflow across viewports |
