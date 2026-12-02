/-!
# One rewrite rule cannot be combinatorially complete

Terms are built from constants, variables and binary application. A rule is a
pair of terms `lhs → rhs`; a step replaces an instance `lhs σ` by `rhs σ` in any
application context. Nothing restricts the shape of `lhs` (nested patterns and
several constants are allowed) or of `rhs` (it may contain constants).

Combinatory completeness in the exact syntactic sense used by Bellot (1985)
requires, among other things, a closed term `I` with `I x ↠ x` and a closed term
`S` with `S x y z ↠ x z (y z)`. We prove:

* an identity witness forces some rule to be collapsing (`rhs` a variable);
* an `S` witness forces some rule to be duplicating;
* a collapsing rule whose right variable occurs in its left side never
  duplicates.

Hence every combinatorially complete rule set has at least two rules, and no
single rule of any shape is combinatorially complete. Only the Lean core is used.
-/

namespace OneRule

inductive Tm where
  | con : Nat → Tm
  | var : Nat → Tm
  | app : Tm → Tm → Tm
  deriving DecidableEq, Repr

def subst (σ : Nat → Tm) : Tm → Tm
  | .con c => .con c
  | .var n => σ n
  | .app a b => .app (subst σ a) (subst σ b)

def occ (v : Nat) : Tm → Nat
  | .con _ => 0
  | .var w => if v = w then 1 else 0
  | .app a b => occ v a + occ v b

def size : Tm → Nat
  | .con _ => 1
  | .var _ => 1
  | .app a b => size a + size b + 1

structure Rule where
  lhs : Tm
  rhs : Tm

inductive Step (R : List Rule) : Tm → Tm → Prop where
  | root {ρ : Rule} (σ : Nat → Tm) : ρ ∈ R → Step R (subst σ ρ.lhs) (subst σ ρ.rhs)
  | left {a b c : Tm} : Step R a b → Step R (.app a c) (.app b c)
  | right {a b c : Tm} : Step R a b → Step R (.app c a) (.app c b)

inductive Reduces (R : List Rule) : Tm → Tm → Prop where
  | refl (a : Tm) : Reduces R a a
  | tail {a b c : Tm} : Reduces R a b → Step R b c → Reduces R a c

/-- Standard well-formedness: every variable of the right side occurs on the left. -/
def WellFormed (ρ : Rule) : Prop := ∀ n, 0 < occ n ρ.rhs → 0 < occ n ρ.lhs

def Collapsing (ρ : Rule) : Prop := ∃ n, ρ.rhs = .var n

/-- No instance of the rule increases the number of occurrences of any variable. -/
def NonDuplicating (ρ : Rule) : Prop :=
  ∀ (σ : Nat → Tm) (v : Nat), occ v (subst σ ρ.rhs) ≤ occ v (subst σ ρ.lhs)

def Closed (t : Tm) : Prop := ∀ v, occ v t = 0

def x : Tm := .var 0
def y : Tm := .var 1
def z : Tm := .var 2

/-! ## Identity forces a collapsing rule -/

theorem subst_eq_var {σ : Nat → Tm} {t : Tm} {n : Nat} (h : subst σ t = .var n) :
    ∃ k, t = .var k := by
  cases t with
  | con c => cases h
  | var k => exact ⟨k, rfl⟩
  | app a b => cases h

theorem step_to_var {R : List Rule} {a : Tm} {n : Nat} (h : Step R a (.var n)) :
    ∃ ρ, ρ ∈ R ∧ Collapsing ρ := by
  generalize hb : Tm.var n = b at h
  cases h with
  | root σ mem =>
      obtain ⟨k, hk⟩ := subst_eq_var hb.symm
      exact ⟨_, mem, k, hk⟩
  | left _ => cases hb
  | right _ => cases hb

theorem identity_needs_collapsing {R : List Rule} {i : Tm}
    (h : Reduces R (.app i x) x) : ∃ ρ, ρ ∈ R ∧ Collapsing ρ := by
  cases h with
  | tail _ last => exact step_to_var last

/-! ## Non-duplicating rules never increase occurrences -/

theorem step_occ_le {R : List Rule} (hR : ∀ ρ, ρ ∈ R → NonDuplicating ρ)
    {a b : Tm} (h : Step R a b) (v : Nat) : occ v b ≤ occ v a := by
  induction h with
  | root σ mem => exact hR _ mem σ v
  | left _ ih => simp only [occ]; omega
  | right _ ih => simp only [occ]; omega

theorem reduces_occ_le {R : List Rule} (hR : ∀ ρ, ρ ∈ R → NonDuplicating ρ)
    {a b : Tm} (h : Reduces R a b) (v : Nat) : occ v b ≤ occ v a := by
  induction h with
  | refl => exact Nat.le_refl _
  | tail _ last ih => exact Nat.le_trans (step_occ_le hR last v) ih

theorem s_needs_duplication {R : List Rule} {s : Tm} (hs : Closed s)
    (h : Reduces R (.app (.app (.app s x) y) z) (.app (.app x z) (.app y z))) :
    ¬ (∀ ρ, ρ ∈ R → NonDuplicating ρ) := by
  intro hR
  have hle := reduces_occ_le hR h 2
  have h0 := hs 2
  simp [occ, x, y, z, h0] at hle

/-! ## A well-formed collapsing rule is non-duplicating -/

theorem occ_var_le_subst (σ : Nat → Tm) (v k : Nat) :
    ∀ t : Tm, 0 < occ k t → occ v (σ k) ≤ occ v (subst σ t)
  | .con _, h => by simp [occ] at h
  | .var w, h => by
      by_cases hk : k = w
      · subst hk; exact Nat.le_refl _
      · simp [occ, hk] at h
  | .app a b, h => by
      simp only [occ] at h
      simp only [subst, occ]
      by_cases ha : 0 < occ k a
      · have := occ_var_le_subst σ v k a ha; omega
      · have hb : 0 < occ k b := by omega
        have := occ_var_le_subst σ v k b hb; omega

theorem collapsing_nonduplicating {ρ : Rule} (wf : WellFormed ρ) (hc : Collapsing ρ) :
    NonDuplicating ρ := by
  obtain ⟨k, hk⟩ := hc
  intro σ v
  have hin : 0 < occ k ρ.lhs := wf k (by simp [hk, occ])
  rw [hk]
  exact occ_var_le_subst σ v k ρ.lhs hin

/-! ## Main results -/

/-- A combinatorially complete rule set has a collapsing rule and a rule that is
not non-duplicating; these cannot be the same rule. -/
theorem complete_needs_two_rules {R : List Rule} (wf : ∀ ρ, ρ ∈ R → WellFormed ρ)
    {i s : Tm} (hs : Closed s)
    (hi : Reduces R (.app i x) x)
    (hS : Reduces R (.app (.app (.app s x) y) z) (.app (.app x z) (.app y z))) :
    ∃ ρ₁ ρ₂, ρ₁ ∈ R ∧ ρ₂ ∈ R ∧ Collapsing ρ₁ ∧ ¬ NonDuplicating ρ₂ ∧ ρ₁ ≠ ρ₂ := by
  obtain ⟨ρ₁, m₁, c₁⟩ := identity_needs_collapsing hi
  have nd := s_needs_duplication hs hS
  -- a rule that is not non-duplicating exists (classical choice of witness)
  have : ∃ ρ₂, ρ₂ ∈ R ∧ ¬ NonDuplicating ρ₂ := by
    apply Classical.byContradiction
    intro hno
    apply nd
    intro τ hτ
    exact Classical.byContradiction (fun hn => hno ⟨τ, hτ, hn⟩)
  obtain ⟨ρ₂, m₂, d₂⟩ := this
  refine ⟨ρ₁, ρ₂, m₁, m₂, c₁, d₂, ?_⟩
  intro e
  subst e
  exact d₂ (collapsing_nonduplicating (wf _ m₁) c₁)

/-- No single well-formed rule, of any shape, admits both a closed identity
witness and a closed `S` witness. -/
theorem no_single_rule_complete {ρ : Rule} (wf : WellFormed ρ) {i s : Tm} (hs : Closed s)
    (hi : Reduces [ρ] (.app i x) x)
    (hS : Reduces [ρ] (.app (.app (.app s x) y) z) (.app (.app x z) (.app y z))) : False := by
  obtain ⟨ρ₁, m₁, c₁⟩ := identity_needs_collapsing hi
  have e : ρ₁ = ρ := List.mem_singleton.mp m₁
  subst e
  apply s_needs_duplication hs hS
  intro τ hτ
  have e : τ = ρ₁ := List.mem_singleton.mp hτ
  subst e
  exact collapsing_nonduplicating wf c₁

/-! ## The contractum of a variable-preserving rule determines the redex -/

theorem subst_congr {σ τ : Nat → Tm} :
    ∀ t : Tm, (∀ n, 0 < occ n t → σ n = τ n) → subst σ t = subst τ t
  | .con _, _ => rfl
  | .var w, h => by simp only [subst]; exact h w (by simp [occ])
  | .app a b, h => by
      simp only [subst]
      rw [subst_congr a (fun n hn => h n (by simp only [occ]; omega)),
          subst_congr b (fun n hn => h n (by simp only [occ]; omega))]

theorem subst_agree {σ τ : Nat → Tm} :
    ∀ t : Tm, subst σ t = subst τ t → ∀ n, 0 < occ n t → σ n = τ n
  | .con _, _, n, hn => by simp [occ] at hn
  | .var w, h, n, hn => by
      by_cases e : n = w
      · subst e; simpa [subst] using h
      · simp [occ, e] at hn
  | .app a b, h, n, hn => by
      simp only [subst, Tm.app.injEq] at h
      simp only [occ] at hn
      by_cases ha : 0 < occ n a
      · exact subst_agree a h.1 n ha
      · exact subst_agree b h.2 n (by omega)

/-- If every variable of the left side occurs on the right side, the contractum
`rhs σ` determines the redex `lhs σ`. -/
theorem contractum_determines_redex {ρ : Rule}
    (vp : ∀ n, 0 < occ n ρ.lhs → 0 < occ n ρ.rhs) {σ τ : Nat → Tm}
    (h : subst σ ρ.rhs = subst τ ρ.rhs) : subst σ ρ.lhs = subst τ ρ.lhs :=
  subst_congr ρ.lhs (fun n hn => subst_agree ρ.rhs h n (vp n hn))

end OneRule

#print axioms OneRule.no_single_rule_complete
#print axioms OneRule.complete_needs_two_rules
#print axioms OneRule.contractum_determines_redex
