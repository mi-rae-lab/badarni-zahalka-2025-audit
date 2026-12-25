module
public import Mathlib.Tactic
@[expose] public section

namespace Audit

-- An unweighted mean inherits a common upper bound.
theorem meanBound {ι : Type} (s : Finset ι) (x : ι → ℝ) (b : ℝ)
    (hn : 0 < s.card) (h : ∀ i ∈ s, x i ≤ b) :
    (∑ i ∈ s, x i) / s.card ≤ b := by
  have hi : (∑ i ∈ s, x i) ≤ ∑ _i ∈ s, b := Finset.sum_le_sum h
  apply (div_le_iff₀ (by positivity : 0 < (s.card : ℝ))).2
  simpa [mul_comm] using hi

-- Sum over centered residuals. The denominator may be a pooled residual df.
noncomputable def moment {ι : Type} (s : Finset ι) (x : ι → ℝ) (d : ℝ) :=
  (∑ i ∈ s, (x i)^2) / d

theorem twoTasks {ι : Type} (s : Finset ι) (x y : ι → ℝ) (d : ℝ) :
    moment s (fun i => x i + y i) d + moment s (fun i => x i - y i) d =
      2 * (moment s x d + moment s y d) := by
  unfold moment
  rw [← add_div, ← add_div, ← mul_div_assoc, ← Finset.sum_add_distrib,
      ← Finset.sum_add_distrib, Finset.mul_sum]
  exact congrArg (fun z : ℝ => z / d) (Finset.sum_congr rfl (fun i _ => by ring))

-- In the complete-case pooled model the two tests constrain one another.
theorem mixedConstraint (a b k vi vs vf vb fi fg : ℝ)
    (hv : vs + vi = 2 * (vf + vb))
    (hi : fi * (k * vi) = (a - b)^2)
    (hg : fg * (k * vs) = (a + b)^2) :
    fg * (2 * (vf + vb) * fi * k - (a - b)^2) = (a + b)^2 * fi := by
  rw [← hv, ← hi, ← hg]
  ring

-- Bounds for errors of paired differences from marginal sample SDs.
theorem covarianceEnvelope (x y c : ℝ) (lo : -x*y ≤ c) (hi : c ≤ x*y) :
    (x-y)^2 ≤ x^2+y^2-2*c ∧ x^2+y^2-2*c ≤ (x+y)^2 := by
  constructor <;> nlinarith

-- Standard BH takes the capped minimum of the scaled sorted suffix.
theorem bhFloor (p : ℝ) (m : ℕ) (s : Finset ℕ) (q : ℕ → ℝ)
    (ne : s.Nonempty) (hp : 0 ≤ p) (hp1 : p ≤ 1)
    (ranks : ∀ j ∈ s, 0 < j ∧ j ≤ m)
    (sorted : ∀ j ∈ s, p ≤ q j) :
    p ≤ min 1 (s.inf' ne (fun j => m * q j / j)) := by
  refine le_min hp1 ((Finset.le_inf'_iff _ _).mpr ?_)
  intro j hj
  obtain ⟨hj0,hjm⟩ := ranks j hj
  apply (le_div_iff₀ (by positivity : 0 < (j : ℝ))).2
  rw [mul_comm p]
  exact mul_le_mul (by exact_mod_cast hjm) (sorted j hj) hp (by positivity)

end Audit

namespace Audit

theorem sexCounts :
    (53 : ℚ) * (9*18-16*10)^2 / (25*28*19*34) = 53/113050 ∧
    (53 : ℚ)/113050 < 255/1000 := by norm_num

theorem interpolation {ι : Type} (s : Finset ι) (x : ι → ℝ)
    (hn : 0 < s.card) (h : ∀ i ∈ s, x i ≤ 3) :
    ¬ 12.5 ≤ (∑ i ∈ s, x i) / s.card := by
  have := meanBound s x 3 hn h
  linarith

-- A removed observation at m + z changes the remaining mean and scatter.
theorem dropOne (z m : ℝ) :
    (28*m - (m+z))/27 = m-z/27 ∧
    z^2 + 27 * ((m-z/27)-m)^2 = (28/27)*z^2 := by
  constructor <;> ring

-- A simple rank-one consistency equation using the table F and prose Λ, if treated as one test.
theorem wilksBox (l f : ℝ) (hl : 0.6755 ≤ l)
    (hf : 13.5535 ≤ f) (he : 2*f*l = 47*(1-l)) : False := by
  have h := mul_le_mul hf hl (by norm_num) (by linarith)
  linarith

end Audit

namespace Audit

-- A coarse common outer box for both display policies.
-- v is pooled V(forward) + V(backward), s is the gap sum,
-- d is the difference of the two gaps, and i is interaction F.
theorem groupBound (v s d i g : ℝ)
    (hv : 9.10 ≤ v) (hs : s^2 ≤ 3.55^2) (hd : d^2 ≤ 1.83^2)
    (hi : 10.65 ≤ i)
    (he : g * (2*v*i*(53/700) - d^2) = s^2*i) : g < 13 := by
  have hvi : 9.10 * i ≤ v * i := mul_le_mul_of_nonneg_right hv (by linarith)
  have hsi : s^2 * i ≤ 3.55^2 * i := mul_le_mul_of_nonneg_right hs (by linarith)
  have den : 0 < 2*v*i*(53/700) - d^2 := by linarith
  by_contra! hg
  have := mul_le_mul_of_nonneg_right hg den.le
  linarith

theorem tableTail (x : ℝ) (hx : 1.7355 ≤ x) (hu : x ≤ 1.737) :
    0.182^2 < (49 / (49+2*x))^49 := by
  have h : (49 / (49+2*1.737) : ℝ) ≤ 49 / (49+2*x) := by
    exact div_le_div_of_nonneg_left (by norm_num) (by linarith) (by linarith)
  apply lt_of_lt_of_le _ (pow_le_pow_left₀ (by norm_num) h 49)
  norm_num

end Audit

namespace Audit

-- Bounds for the first question in the article, subtracting separately
-- quantified peaks. The two SD sums include full last-place slack.
theorem fczCounts (n m : ℝ)
    (hn : (n = 22 ∧ m = 28) ∨ (n = 23 ∧ m = 27) ∨
      (n = 24 ∧ m = 26) ∨ (n = 25 ∧ m = 25) ∨ (n = 25 ∧ m = 28)) :
    6.54^2/n + 6.21^2/m < 3.322 := by
  rcases hn with ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩ <;> norm_num

theorem fczSignal (d v n m : ℝ) (hd : d ≤ -4.70)
    (hv : v ≤ 6.54^2/n + 6.21^2/m)
    (hn : (n = 22 ∧ m = 28) ∨ (n = 23 ∧ m = 27) ∨
      (n = 24 ∧ m = 26) ∨ (n = 25 ∧ m = 25) ∨ (n = 25 ∧ m = 28)) :
    2.578^2 * v < d^2 := by
  have h := hv.trans_lt (fczCounts n m hn)
  nlinarith [sq_nonneg (d + 4.70)]

-- Each term of the available-case variance estimate is a PSD quadratic form.
theorem overlapPSD (x y n m k : ℝ) (hn : 0 < n) (hm : 0 < m)
    (h : k^2 ≤ n*m) :
    0 ≤ x^2/n + y^2/m - 2*k*x*y/(n*m) := by
  have h1 := mul_nonneg (sub_nonneg.mpr h) (sq_nonneg y)
  have h2 : 0 ≤ (m*x - k*y)^2 := sq_nonneg _
  have h3 : 0 ≤ m*x^2 + n*y^2 - 2*k*x*y := by
    apply nonneg_of_mul_nonneg_right _ hm
    nlinarith
  field_simp
  nlinarith

theorem waveSignal (d v s : ℝ) (hd : d ≤ -5.37)
    (hs : s^2 ≤ 27/26 * 4.54^2)
    (hv : v ≤ (5.48+3.06)^2/25 + 5.57^2/27 + s^2/28 + 2*5.57*s/28) :
    2.078^2 * v < d^2 := by
  have h1 : s ≤ 4.627 := by nlinarith [sq_nonneg (s - 4.627)]
  have h2 : v < 6.672 := by linarith
  nlinarith [sq_nonneg (d + 5.37)]

-- Primitive polynomial of (1-u^2)^(df/2-1) at even df.
-- The substitution into a Student integral and its monotonicity are external.
def area20 (u : ℚ) : ℚ :=
  u - 9*u^3/3 + 36*u^5/5 - 84*u^7/7 + 126*u^9/9 - 126*u^11/11
  + 84*u^13/13 - 36*u^15/15 + 9*u^17/17 - 1*u^19/19

theorem tail20 :
    (0.4994 : ℚ)^2 * (20+2.578^2) < 2.578^2 ∧
    0 < area20 1 ∧ 1 - area20 0.4994 / area20 1 < 0.018 := by
  norm_num [area20]

def area24 (u : ℚ) : ℚ :=
  u - 11*u^3/3 + 55*u^5/5 - 165*u^7/7 + 330*u^9/9 - 462*u^11/11
  + 462*u^13/13 - 330*u^15/15 + 165*u^17/17 - 55*u^19/19 + 11*u^21/21 - 1*u^23/23

theorem tail24 :
    (0.3904 : ℚ)^2 * (24+2.078^2) < 2.078^2 ∧
    0 < area24 1 ∧ 1 - area24 0.3904 / area24 1 < 0.049 := by
  norm_num [area24]

end Audit
