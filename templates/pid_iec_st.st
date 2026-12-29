(* IEC-61131-3 Structured Text — FX5U / TwinCAT *)
err := sp - pv;
dRaw := (err - prevErr) / 0.01;
dFilt := dFilt + 0.333 * (dRaw - dFilt);
uRaw := kp * err + ki * (integ + err * 0.01) + kd * dFilt;
u := LIMIT(-100.0, uRaw, 100.0);
IF u = uRaw THEN
    integ := integ + err * 0.01;
END_IF;
prevErr := err;
