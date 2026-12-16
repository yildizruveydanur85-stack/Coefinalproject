
def decode_float8(bits):
    if bits == 0:
        return 0.0

    sign = (bits >> 7) & 1
    exponent = (bits >> 4) & 0b111
    mantissa = bits & 0b1111

    real_exponent = exponent - 4
    mantissa_value = mantissa / 16
    value = mantissa_value * (2 ** real_exponent)

    if sign == 1:
        value = -value

    return value


def encode_float(numerator, denominator=1):
    if denominator == 0:
        raise ValueError("Denominator cannot be zero")

    if numerator == 0:
        return 0

    sign = 0

    if numerator < 0:
        sign = 1
        numerator = -numerator

    if denominator < 0:
        sign = 1 - sign
        denominator = -denominator

    exponent = 0

    while numerator >= denominator:
        denominator *= 2
        exponent += 1

    while numerator * 2 < denominator:
        numerator *= 2
        exponent -= 1

    stored_exponent = exponent + 4

    if stored_exponent > 7:
        raise OverflowError("FLOAT OVERFLOW")

    if stored_exponent < 0:
        return 0

    mantissa = (numerator * 16) // denominator

    result = (sign << 7) | (stored_exponent << 4) | mantissa

    return result


def add_float8(a, b):
    if a == 0:
        return b
    if b == 0:
        return a

    sign_a = (a >> 7) & 1
    exp_a = (a >> 4) & 0b111
    mant_a = a & 0b1111

    sign_b = (b >> 7) & 1
    exp_b = (b >> 4) & 0b111
    mant_b = b & 0b1111

    if exp_a > exp_b:
        mant_b >>= exp_a - exp_b
        result_exp = exp_a
    else:
        mant_a >>= exp_b - exp_a
        result_exp = exp_b

    if sign_a == sign_b:
        result_mantissa = mant_a + mant_b
        result_sign = sign_a
    else:
        if mant_a >= mant_b:
            result_mantissa = mant_a - mant_b
            result_sign = sign_a
        else:
            result_mantissa = mant_b - mant_a
            result_sign = sign_b

    if result_mantissa == 0:
        return 0

    while result_mantissa >= 16:
        result_mantissa >>= 1
        result_exp += 1

    while result_mantissa < 8:
        result_mantissa <<= 1
        result_exp -= 1

    if result_exp > 7:
        raise OverflowError("FLOAT OVERFLOW")

    if result_exp < 0:
        return 0

    mantissa = result_mantissa & 0b1111

    return (result_sign << 7) | (result_exp << 4) | mantissa
