// Small numeric benchmark module (compatible with ba.py translate, ba.py --ast, and 2blood).

pub fn add_i32(a: i32, b: i32) -> i32 {
    a + b
}

pub fn sub_i32(a: i32, b: i32) -> i32 {
    a - b
}

pub fn mul_i32(a: i32, b: i32) -> i32 {
    a * b
}

pub fn clamp_score(x: i64, lo: i64, hi: i64) -> i64 {
    if x < lo {
        lo
    } else if x > hi {
        hi
    } else {
        x
    }
}

pub fn poly_f64(x: f64) -> f64 {
    let x2 = x * x;
    x2 + 2.0 * x + 1.0
}

pub fn abs_diff_u64(a: u64, b: u64) -> u64 {
    if a > b {
        a - b
    } else {
        b - a
    }
}

pub fn step_energy(mass: f64, vel: f64) -> f64 {
    let half = 0.5;
    half * mass * vel * vel
}

pub fn weighted_mix(a: i64, b: i64, c: i64) -> i64 {
    let left = a * 3 + b * 5;
    let right = c * 7;
    if left > right {
        left - right
    } else {
        right - left
    }
}
