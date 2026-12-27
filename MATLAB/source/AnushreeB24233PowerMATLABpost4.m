clc;
clear;
format short g;

Sbase = 100;
tol = 1e-6;
maxIter = 50;

% Bus types: 1 = Slack, 2 = PV, 3 = PQ
% Bus columns: [type, Vset(pu), angle(deg), Pg(MW), Qg(Mvar), Pl(MW), Ql(Mvar)]
bus = [
    1 1.060 0 0  0  0    0;
    2 1.045 0 40 0 20   10;
    2 1.030 0 30 0 20   15;
    3 1.000 0 0  0 50   30;
    3 1.000 0 0  0 62.4 41.6
];

% Line columns: [from_bus, to_bus, R(pu), X(pu), B_over_2(pu)]
line = [
    1 2 0.02 0.06 0.030;
    1 3 0.08 0.24 0.025;
    2 3 0.06 0.18 0.020;
    2 4 0.06 0.18 0.020;
    2 5 0.04 0.12 0.015;
    3 4 0.01 0.03 0.010;
    4 5 0.08 0.24 0.025
];

nb = size(bus,1);
nl = size(line,1);

type = bus(:,1);
slack = find(type == 1);
pv = find(type == 2);
pq = find(type == 3);

if numel(slack) ~= 1
    error('The network must have exactly one slack bus.');
end

if any(any(line(:,1:2) < 1)) || any(any(line(:,1:2) > nb))
    error('Line data contains a bus number outside the bus table.');
end

V = bus(:,2);
delta = deg2rad(bus(:,3));

Pspec = (bus(:,4) - bus(:,6))/Sbase;
Qspec = (bus(:,5) - bus(:,7))/Sbase;

Ybus = complex(zeros(nb,nb));

for k = 1:nl
    i = line(k,1);
    j = line(k,2);
    r = line(k,3);
    x = line(k,4);
    b2 = line(k,5);

    y = 1/(r + 1i*x);

    Ybus(i,i) = Ybus(i,i) + y + 1i*b2;
    Ybus(j,j) = Ybus(j,j) + y + 1i*b2;
    Ybus(i,j) = Ybus(i,j) - y;
    Ybus(j,i) = Ybus(j,i) - y;
end

G = real(Ybus);
B = imag(Ybus);
angleBuses = setdiff((1:nb)', slack);
voltageBuses = pq;

converged = false;
mismatchMax = Inf;

for iter = 1:maxIter
    Vcomplex = V .* exp(1i*delta);
    Scalc = Vcomplex .* conj(Ybus*Vcomplex);
    Pcalc = real(Scalc);
    Qcalc = imag(Scalc);

    mismatch = [
        Pspec(angleBuses) - Pcalc(angleBuses);
        Qspec(voltageBuses) - Qcalc(voltageBuses)
    ];

    mismatchMax = max(abs(mismatch));

    if mismatchMax < tol
        converged = true;
        break;
    end

    nAng = numel(angleBuses);
    nVolt = numel(voltageBuses);
    J = zeros(nAng+nVolt,nAng+nVolt);

    % H = dP/d(delta)
    for a = 1:nAng
        i = angleBuses(a);
        for b = 1:nAng
            k = angleBuses(b);
            if i == k
                J(a,b) = -Qcalc(i) - B(i,i)*V(i)^2;
            else
                theta = delta(i)-delta(k);
                J(a,b) = V(i)*V(k)*(G(i,k)*sin(theta)-B(i,k)*cos(theta));
            end
        end
    end

    % N = dP/dV
    for a = 1:nAng
        i = angleBuses(a);
        for b = 1:nVolt
            k = voltageBuses(b);
            if i == k
                J(a,nAng+b) = Pcalc(i)/V(i) + G(i,i)*V(i);
            else
                theta = delta(i)-delta(k);
                J(a,nAng+b) = V(i)*(G(i,k)*cos(theta)+B(i,k)*sin(theta));
            end
        end
    end

    % M = dQ/d(delta)
    for a = 1:nVolt
        i = voltageBuses(a);
        row = nAng+a;
        for b = 1:nAng
            k = angleBuses(b);
            if i == k
                J(row,b) = Pcalc(i) - G(i,i)*V(i)^2;
            else
                theta = delta(i)-delta(k);
                J(row,b) = -V(i)*V(k)*(G(i,k)*cos(theta)+B(i,k)*sin(theta));
            end
        end
    end

    % L = dQ/dV
    for a = 1:nVolt
        i = voltageBuses(a);
        row = nAng+a;
        for b = 1:nVolt
            k = voltageBuses(b);
            if i == k
                J(row,nAng+b) = Qcalc(i)/V(i) - B(i,i)*V(i);
            else
                theta = delta(i)-delta(k);
                J(row,nAng+b) = V(i)*(G(i,k)*sin(theta)-B(i,k)*cos(theta));
            end
        end
    end

    correction = J \ mismatch;

    delta(angleBuses) = delta(angleBuses) + correction(1:nAng);
    V(voltageBuses) = V(voltageBuses) + correction(nAng+1:end);

    % Keep specified voltage magnitudes at slack and PV buses.
    V(slack) = bus(slack,2);
    V(pv) = bus(pv,2);
end

Vcomplex = V .* exp(1i*delta);
Scalc = Vcomplex .* conj(Ybus*Vcomplex);
Pcalc = real(Scalc);
Qcalc = imag(Scalc);
mismatch = [
    Pspec(angleBuses) - Pcalc(angleBuses);
    Qspec(voltageBuses) - Qcalc(voltageBuses)
];
mismatchMax = max(abs(mismatch));

fprintf('\nNEWTON-RAPHSON LOAD FLOW RESULTS\n');
fprintf('================================\n');
if converged
    fprintf('Converged: Yes\n');
else
    fprintf('Converged: No\n');
end
fprintf('Iterations: %d\n', iter);
fprintf('Maximum mismatch: %.10g pu\n', mismatchMax);

if ~converged
    warning('Load flow did not converge within %d iterations.', maxIter);
end

busResults = table((1:nb)', type, V, rad2deg(delta), ...
    Pcalc*Sbase, Qcalc*Sbase, bus(:,4), bus(:,5), bus(:,6), bus(:,7), ...
    'VariableNames', {'Bus','Type','Voltage_pu','Angle_deg', ...
    'NetInjection_P_MW','NetInjection_Q_Mvar','Pg_MW','Qg_Mvar','Pl_MW','Ql_Mvar'});

% Slack and PV generator reactive/real power are inferred from the solved injection.
busResults.Pg_MW(slack) = Pcalc(slack)*Sbase + bus(slack,6);
busResults.Qg_Mvar(slack) = Qcalc(slack)*Sbase + bus(slack,7);
busResults.Qg_Mvar(pv) = Qcalc(pv)*Sbase + bus(pv,7);
busResults.Pg_MW(pv) = Pcalc(pv)*Sbase + bus(pv,6);

fprintf('\nBUS RESULTS\n');
disp(busResults);

% Calculate line-end powers using the nominal-pi model.
fromP = zeros(nl,1);
fromQ = zeros(nl,1);
toP = zeros(nl,1);
toQ = zeros(nl,1);

for k = 1:nl
    i = line(k,1);
    j = line(k,2);
    r = line(k,3);
    x = line(k,4);
    b2 = line(k,5);
    y = 1/(r + 1i*x);

    Ifrom = (Vcomplex(i)-Vcomplex(j))*y + Vcomplex(i)*(1i*b2);
    Ito = (Vcomplex(j)-Vcomplex(i))*y + Vcomplex(j)*(1i*b2);

    Sfrom = Vcomplex(i)*conj(Ifrom)*Sbase;
    Sto = Vcomplex(j)*conj(Ito)*Sbase;

    fromP(k) = real(Sfrom);
    fromQ(k) = imag(Sfrom);
    toP(k) = real(Sto);
    toQ(k) = imag(Sto);
end

lineResults = table(line(:,1), line(:,2), fromP, fromQ, toP, toQ, ...
    fromP+toP, fromQ+toQ, ...
    'VariableNames', {'FromBus','ToBus','P_from_MW','Q_from_Mvar', ...
    'P_to_MW','Q_to_Mvar','P_loss_MW','Q_net_Mvar'});

fprintf('\nLINE FLOW RESULTS (positive power is into the line from each end)\n');
disp(lineResults);

totalPLoss = sum(fromP+toP);
totalQNet = sum(fromQ+toQ);

fprintf('Total real power loss: %.6f MW\n', totalPLoss);
fprintf('Net reactive line absorption (negative means net injection): %.6f Mvar\n', totalQNet);
fprintf('Specified tolerance: %.1e pu\n', tol);
fprintf('Maximum iterations: %d\n', maxIter);
