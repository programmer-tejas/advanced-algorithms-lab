"""Industry 4.0 and Digital Transformation (IDT) lab: page content.

Source: IDT laboratory manual, Practicals 01-08. All numbers are copied from
the manual's sample runs. Edit here, then run `python3 tools/build.py`.
"""
from content import table, steps


def flow(items):
    """A simple left-to-right block diagram that wraps on small screens."""
    boxes = '<span class="arrow">→</span>'.join(f'<span class="fbox">{i}</span>' for i in items)
    return f'<div class="flow">{boxes}</div>'


def formula(text):
    return f'<pre class="plain formula">{text}</pre>'


SUBJECT = dict(
    title="Industry 4.0 and Digital Transformation Lab",
    short="IDT",
    subtitle="Concepts, Key Results &amp; Viva Revision",
    note="8 practicals from the lab manual · Aim · Key concepts · Example · Key results · Top 10 viva questions",
)

PRACTICALS = [
    # ------------------------------------------------------------------ 01
    dict(
        slug="p01-iiot-mqtt-sensor-network", num="01", label="Practical 01",
        title="IIoT Sensor Network over MQTT with Real-Time Visualisation",
        short="IIoT Sensor Network over MQTT", kind="IIoT · MQTT",
        blurb="Sensor → MQTT broker → live dashboard with alarms.",
        keywords="iiot mqtt broker publish subscribe qos retain last will lwt topic wildcard hysteresis dashboard sensor dht22",
        aim="Simulate an IIoT temperature/humidity sensor network using the <strong>MQTT</strong> protocol and visualise the "
            "real-time data on a Python dashboard, with threshold alarms, retained status and Last-Will handling.",
        concepts=(
            "<p><strong>IIoT (Industrial Internet of Things)</strong> connects machines and sensors on the shop floor so their data "
            "reaches people and software that make decisions. A sensor alone is not IIoT; its data must reach a decision-maker.</p>"
            + table(["IIoT layer", "Job", "In this practical"], [
                ["Sensing", "Measure the physical value", "DHT22-type temperature + humidity sensor, 1 reading/second"],
                ["Network", "Carry the data", "MQTT 3.1.1 over TCP, port 18830"],
                ["Platform", "Route and buffer messages", "MQTT broker (Mosquitto / amqtt)"],
                ["Application", "Store, show, alarm", "Python subscriber + Matplotlib dashboard"],
            ])
            + "<p><strong>MQTT</strong> is a lightweight <strong>publish/subscribe</strong> protocol. The sensor <em>publishes</em> to a "
              "<strong>topic</strong>; the <strong>broker</strong> forwards it to every client that <em>subscribed</em> to that topic. "
              "Publisher and subscriber never talk directly.</p>"
            + table(["MQTT feature", "Meaning", "Used here"], [
                ["Topic", "Hierarchical name with <code>/</code>", "<code>factory/line-1/zone-a/temperature</code>"],
                ["Wildcard <code>+</code>", "Matches exactly one level", "Dashboard subscribes to <code>factory/line-1/zone-a/+</code>"],
                ["Wildcard <code>#</code>", "Matches all remaining levels", "Not used (kept narrow on purpose)"],
                ["QoS 0 / 1 / 2", "At most once / at least once / exactly once", "QoS 1 for every reading"],
                ["Retain", "Broker keeps last message for new subscribers", "Status topic (online/offline)"],
                ["Last Will (LWT)", "Broker publishes it if the client dies", "<code>state = offline</code>"],
                ["Keep-alive", "Heartbeat interval", "15 s"],
            ])
            + "<p><strong>Alarm with hysteresis:</strong> raise when temperature &gt; <strong>32 °C</strong> (humidity &gt; 68 %), "
              "clear only when it falls below <strong>31 °C</strong> (humidity &lt; 66 %). The gap stops the alarm from flickering.</p>"
        ),
        example=(
            flow(["DHT22 sensor<br><small>1 Hz sampling</small>", "MQTT publisher<br><small>QoS 1 + Last Will</small>",
                  "MQTT broker<br><small>127.0.0.1:18830</small>", "Dashboard subscriber<br><small>zone-a/+</small>",
                  "Live dashboard<br><small>alarms + CSV</small>"])
            + "<p><strong>One message (JSON payload):</strong></p>"
            + formula('{"ts":"2026-12-10T04:04:31.120+00:00","seq":12,"sensor_id":"DHT22-A-01",\n'
                      ' "metric":"temperature","value":29.33,"unit":"C"}')
            + "<p><strong>Run:</strong> 30 samples at 0.2 s. A cooling fault (blocked filter) starts at sample 18 and adds up to 4.5 °C.</p>"
            + table(["Seq", "Temperature (°C)", "Humidity (% RH)", "Temperature state"], [
                ["0", "28.10", "60.37", "NORMAL"], ["10", "28.83", "60.94", "NORMAL"], ["20", "30.29", "60.16", "NORMAL"],
                ["25", "31.97", "57.79", "NORMAL"], ["26", "32.40", "56.68", "<span class='no'>ALARM raised</span>"],
                ["29", "33.34", "55.27", "ALARM"],
            ])
        ),
        results=[
            ("Messages received", "60 (30 temperature + 30 humidity)"),
            ("Alarms raised", "1 — temperature 32.40 °C at sample 26"),
            ("Temperature min / max / mean", "27.86 / 33.34 / 29.84 °C"),
            ("Humidity min / max / mean", "55.27 / 61.83 / 59.87 % RH"),
            ("Final state", "Temperature ALARM, humidity NORMAL"),
            ("LWT test", "Client killed with SIGKILL → broker published <code>{\"state\": \"offline\"}</code>"),
        ],
        viva=[
            ("What is IIoT? Name its layers.",
             "IIoT connects industrial machines and sensors so their data reaches decision-makers. Four layers: "
             "<strong>Sensing</strong> (DHT22 sensor), <strong>Network</strong> (MQTT over TCP), <strong>Platform</strong> "
             "(broker) and <strong>Application</strong> (dashboard + alarms)."),
            ("What is MQTT and how does publish/subscribe work?",
             "MQTT is a lightweight messaging protocol for small devices and weak networks. The sensor <em>publishes</em> to a topic, "
             "the <strong>broker</strong> forwards it to all <em>subscribers</em> of that topic. Example: the sensor publishes to "
             "<code>factory/line-1/zone-a/temperature</code>; the dashboard receives it without knowing the sensor."),
            ("Why is MQTT preferred over HTTP for shop-floor telemetry?",
             "HTTP is request/response: each reading needs a request and the server must be addressed directly. MQTT keeps "
             "<strong>one long-lived TCP connection</strong>, has only a <strong>2-byte fixed header</strong>, decouples sender and "
             "receiver through the broker, and handles weak links with QoS and Last Will. So it uses less bandwidth for many small readings."),
            ("Explain QoS 0, 1 and 2. Which one did you use and why?",
             "QoS 0 = at most once (may be lost). QoS 1 = at least once (resent until PUBACK, may duplicate). QoS 2 = exactly once "
             "(4-way handshake, slowest). We used <strong>QoS 1</strong>: losing a reading is worse than a duplicate, and the "
             "<code>seq</code> number lets us detect duplicates."),
            ("What is a topic? What do the wildcards + and # mean?",
             "A topic is a hierarchical name like <code>factory/line-1/zone-a/temperature</code>. <code>+</code> matches exactly "
             "one level, <code>#</code> matches all remaining levels. The dashboard uses <code>factory/line-1/zone-a/+</code> so it "
             "gets temperature, humidity and status of zone A only, never another zone."),
            ("What does the retained flag do?",
             "The broker stores the last retained message of a topic and sends it immediately to any new subscriber. We retain only "
             "the <strong>status</strong> topic (online/offline). We do not retain measurements, because a new client would get an old "
             "value as if it were current."),
            ("What is Last Will and Testament (LWT)?",
             "A message the client registers at CONNECT. If the client disconnects badly (keep-alive timeout, crash), the broker publishes "
             "it. A clean DISCONNECT discards it. Here the will is <code>state = offline</code>; when we killed the client with SIGKILL "
             "the broker published offline."),
            ("What is hysteresis in alarms and why is it needed?",
             "Two levels instead of one: raise above <strong>32 °C</strong>, clear only below <strong>31 °C</strong>. With a single "
             "limit, a value around 32 °C would switch the alarm on/off every sample (chatter). In our run several samples were above "
             "the limit but only <strong>one</strong> alarm was raised."),
            ("Why did 30 samples give 60 messages?",
             "Each sample is split into two topics: temperature and humidity. Separate topics let a temperature-only consumer subscribe "
             "without receiving humidity. Cost: double traffic; benefit: finer access control and simpler consumers."),
            ("What was the result and why did humidity not raise an alarm?",
             "60 messages received, <strong>one temperature alarm at 32.40 °C (sample 26)</strong>, final state temperature ALARM, "
             "humidity NORMAL. The injected fault (blocked filter) heats the cabinet and <em>lowers</em> humidity, so humidity stayed "
             "below its 68 % limit."),
        ],
    ),
    # ------------------------------------------------------------------ 02
    dict(
        slug="p02-plc-ladder-logic", num="02", label="Practical 02",
        title="PLC Ladder Logic for a Conveyor and a Traffic Light",
        short="PLC Ladder Logic", kind="Automation · PLC",
        blurb="Scan cycle, seal-in, TON timer, SET/RESET, interlocks.",
        keywords="plc ladder logic scan cycle seal-in holding circuit normally open closed no nc coil set reset ton timer conveyor traffic light iec 61131 openplc",
        aim="Design and simulate <strong>ladder-logic</strong> programs for a <strong>conveyor belt</strong> and a "
            "<strong>traffic-light</strong> controller, and verify the scan cycle, seal-in latch, timer operation and safety interlocks.",
        concepts=(
            "<p>A <strong>PLC (Programmable Logic Controller)</strong> is a rugged industrial computer that controls machines. "
            "It runs the same <strong>scan cycle</strong> forever:</p>"
            + steps(["<strong>Read inputs</strong> into the input image table.",
                     "<strong>Solve the ladder</strong> left to right, top to bottom.",
                     "<strong>Write outputs</strong> to motors, lamps, alarms."])
            + "<p>Scan time here is <strong>50 ms</strong>: an input change is seen at most 50 ms later. This fixed, repeatable cycle "
              "is what makes a PLC deterministic.</p>"
            + table(["Symbol", "Name", "Behaviour"], [
                ["<code>—| |—</code>", "Normally-open (NO) contact", "True when the tag is true"],
                ["<code>—|/|—</code>", "Normally-closed (NC) contact", "True when the tag is false"],
                ["<code>—( )—</code>", "Coil", "Output = rung condition"],
                ["<code>—( S )—</code>", "Set coil", "Latches the tag ON"],
                ["<code>—( R )—</code>", "Reset coil", "Unlatches the tag"],
                ["<code>—[TON]—</code>", "On-delay timer", "Done bit after the rung stays true for the preset"],
            ])
            + "<p><strong>Conveyor rung (seal-in):</strong></p>"
            + formula("Motor = (Start OR Motor) AND NOT Stop AND NOT EStop AND NOT JamLatched")
            + "<p>A jam sensor that stays true for <strong>0.5 s</strong> (TON) latches a jam bit, stops the motor and turns on "
              "alarm + horn. Stop or E-stop clears the jam; the motor does not restart by itself.</p>"
            + "<p><strong>Traffic light:</strong> RED <strong>6 s</strong> → GREEN <strong>5 s</strong> → AMBER <strong>2 s</strong> "
              "→ RED…, using three TON timers and SET/RESET coils. Stop resets all phases.</p>"
        ),
        example=(
            flow(["Field inputs<br><small>start / stop / E-stop / jam</small>", "Input image<br><small>read once per scan</small>",
                  "Ladder solver<br><small>contacts, coils, TON</small>", "Output image<br><small>motor, lamps, alarm</small>",
                  "Plant<br><small>scan = 50 ms</small>"])
            + "<p><strong>Conveyor run</strong> (Start at 0.5 s, jam 3.0–3.7 s, Stop at 6.0 s):</p>"
            + table(["Time (s)", "Event", "Motor", "Jam latched", "Alarm"], [
                ["0.00", "Idle", "0", "0", "0"], ["0.50", "Start pressed", "1", "0", "0"],
                ["0.90", "Start released, seal-in holds", "1", "0", "0"], ["3.00", "Jam sensor true", "1", "0", "0"],
                ["3.45", "TON reaches 0.5 s", "0", "1", "1"], ["3.70", "Jam clears, latch holds", "0", "1", "1"],
                ["6.00", "Stop pressed, latch reset", "0", "0", "0"],
            ])
            + "<p><strong>Traffic-light run</strong> (Start 0.5 s, Stop 18.0 s):</p>"
            + table(["Time (s)", "Red", "Green", "Amber", "Event"], [
                ["0.00", "0", "0", "0", "All dark"], ["0.50", "1", "0", "0", "Start → RED"],
                ["6.50", "0", "1", "0", "RED timer done"], ["11.50", "0", "0", "1", "GREEN timer done"],
                ["13.50", "1", "0", "0", "AMBER timer done"], ["18.00", "0", "0", "0", "Stop pressed"],
            ])
        ),
        results=[
            ("Scan period", "50 ms (conveyor 200 scans = 10 s, traffic 400 scans = 20 s)"),
            ("Conveyor assertions", "6 / 6 PASS — seal-in, jam stop, latched alarm, safe reset"),
            ("Jam filter", "0.5 s TON = 10 scans; motor stopped at 3.45 s"),
            ("Traffic phases", "6.0 s / 5.0 s / 2.0 s, within one scan (50 ms)"),
            ("Traffic assertions", "5 / 5 PASS — at most one lamp on in every scan"),
        ],
        viva=[
            ("What is a PLC?",
             "A Programmable Logic Controller is a rugged industrial computer that reads sensors/switches, runs a control program and "
             "drives motors, valves and lamps. Example: here it starts/stops a conveyor and sequences a traffic light."),
            ("What is the PLC scan cycle and why does it matter?",
             "Read all inputs → solve the ladder top to bottom → write all outputs, repeated every scan (50 ms here). The program sees a "
             "consistent snapshot of inputs, and the scan time decides how fast outputs react."),
            ("What is ladder logic? Explain NO, NC contact and coil.",
             "A graphical PLC language that looks like relay wiring. <strong>NO</strong> contact passes power when the tag is true, "
             "<strong>NC</strong> when it is false, and a <strong>coil</strong> sets the output to the rung result. It is one of the "
             "IEC 61131-3 PLC languages."),
            ("What is a seal-in (holding) circuit?",
             "The motor's own contact is wired in <strong>parallel with Start</strong>. Once the motor is ON, it keeps the rung true "
             "after Start is released. Stop, E-stop or a jam in series break it. Example: Start released at 0.90 s, motor stays ON."),
            ("Why are Stop and E-stop wired normally-closed?",
             "Fail-safe: a healthy circuit keeps the contact closed. A broken wire, loose terminal or power loss opens it and "
             "<strong>stops the machine</strong>. A normally-open Stop would fail dangerously (broken wire = cannot stop)."),
            ("How does a TON timer work? Why use it for the jam sensor?",
             "TON counts time while its rung is true; when it reaches the preset the done bit turns ON. If the rung goes false, it "
             "resets. The 0.5 s preset ignores a carton passing the sensor briefly but stops the belt on a real jam (at 50 ms scan = 10 scans)."),
            ("What is the difference between a coil and SET/RESET coils?",
             "A normal coil follows the rung every scan. SET latches the bit ON and it stays ON until a RESET coil clears it. Example: "
             "the jam bit is SET by the timer and RESET only by Stop/E-stop."),
            ("How is the traffic-light sequence built, and how do you ensure only one lamp is ON?",
             "Each phase is a bit with its own TON (RED 6 s, GREEN 5 s, AMBER 2 s). The timer-done contact SETs the next phase and "
             "RESETs the current one in the same scan. The test checks every scan that the sum of lamp bits is never more than one."),
            ("Why does rung order matter?",
             "Rungs are solved top to bottom. If the motor rung came before the jam latch, one scan could show motor ON and alarm ON "
             "together. Solving safety/jam rungs first removes that overlap — a real PLC design rule."),
            ("Why was the ladder simulated in Python? How does it map to a real PLC?",
             "Python gives a deterministic 50 ms scan and a full CSV trace without PLC hardware. The rung notation (AND, OR, NOT, TON) "
             "maps one-to-one to the OpenPLC ladder editor and IEC 61131-3 Structured Text, so it can be ported to OpenPLC or a Siemens S7-1200."),
        ],
    ),
    # ------------------------------------------------------------------ 03
    dict(
        slug="p03-predictive-maintenance-cmapss", num="03", label="Practical 03",
        title="Predictive Maintenance on NASA C-MAPSS with Machine Learning",
        short="Predictive Maintenance (NASA C-MAPSS)", kind="AI/ML · RUL",
        blurb="Predict remaining useful life of turbofan engines.",
        keywords="predictive maintenance nasa cmapss c-mapss fd001 rul remaining useful life machine learning random forest gradient boosting linear regression rmse mae r2 nasa score leakage feature engineering",
        aim="Build and evaluate a machine-learning <strong>predictive-maintenance</strong> model on the NASA <strong>C-MAPSS FD001</strong> "
            "turbofan dataset that predicts <strong>Remaining Useful Life (RUL)</strong> from sensor history, and compare a linear "
            "baseline with tree-based ensembles.",
        concepts=(
            "<p><strong>Predictive maintenance</strong> repairs a machine <em>just before</em> it is predicted to fail, using sensor "
            "data — instead of waiting for breakdown (reactive) or servicing on a fixed calendar (preventive).</p>"
            "<p><strong>RUL</strong> = number of cycles left before failure. It is a <strong>regression</strong> problem "
            "(continuous number).</p>"
            + table(["C-MAPSS FD001", "Value"], [
                ["Training engines / rows", "100 / 20,631"], ["Test engines / rows", "100 / 13,096"],
                ["Columns", "unit, cycle, 3 settings, 21 sensors"],
                ["Condition / fault", "1 operating condition, 1 fault mode (HPC degradation)"],
                ["Target", "RUL = last cycle − current cycle, <strong>capped at 125</strong>"],
            ])
            + "<p><strong>Feature engineering</strong> (per engine, sorted by cycle): raw value, <code>mean5</code> (mean of last 5 "
              "cycles, removes noise), <code>std5</code> (instability), <code>slope</code> = x(t) − x(t−1) (rate of change).</p>"
            + "<p><strong>Split by engine:</strong> 80 engines for fitting, 20 for validation; the test set is used only once.</p>"
            + "<p><strong>Metrics:</strong> RMSE (penalises big errors), MAE (average error in cycles), R² (variance explained), and the "
              "asymmetric <strong>NASA score</strong> (late predictions punished more):</p>"
            + formula("score = Σ(d<0) (e^(−d/13) − 1) + Σ(d≥0) (e^(d/10) − 1),   d = predicted − true")
        ),
        example=(
            flow(["C-MAPSS FD001<br><small>100 engines</small>", "Clean + features<br><small>drop constants, window 5</small>",
                  "Split by engine<br><small>80 fit / 20 val</small>", "Train<br><small>Linear | RF | GB</small>",
                  "Select + test<br><small>1 row per engine</small>"])
            + table(["Model", "Validation RMSE", "Test RMSE", "Test MAE", "Test R²", "NASA score"], [
                ["Linear Regression", "20.609", "21.927", "17.573", "0.722", "1,473.15"],
                ["<strong>Random Forest</strong> (selected)", "<strong>17.508</strong>", "19.159", "13.697", "0.787", "1,697.97"],
                ["Gradient Boosting", "17.643", "19.109", "13.814", "0.789", "1,161.31"],
            ])
            + "<p><strong>Example predictions:</strong> engine 4 true 82 → predicted 84.6 (+2.6); engine 3 true 69 → predicted 44.1 "
              "(−24.9, early); engine 2 true 98 → predicted 123.0 (+25.0, late).</p>"
        ),
        results=[
            ("Selected model", "Random Forest, 250 trees (best validation RMSE 17.508)"),
            ("Test RMSE / MAE / R²", "19.16 cycles / 13.70 cycles / 0.787"),
            ("Features used", "68"),
            ("Top feature", "<code>s4_mean5</code> (importance 0.534), then s11_mean5 (0.164), s9_mean5 (0.089)"),
            ("Mean prediction error", "+2.9 cycles"),
            ("Use", "Good for maintenance triage, not for sole shutdown decisions"),
        ],
        viva=[
            ("What is predictive maintenance? How is it different from preventive maintenance?",
             "Predictive maintenance uses sensor data to predict failure and services the machine just in time. Preventive maintenance "
             "services on a fixed schedule even if healthy; reactive repairs after breakdown. Predictive saves both downtime and unnecessary work."),
            ("What is RUL and why is it a regression problem?",
             "Remaining Useful Life = cycles left before failure. It is a continuous, ordered number (e.g. 82 cycles), so we use "
             "regression. Classification would only say “healthy/faulty” and lose the distance to failure that planners need."),
            ("What is the C-MAPSS FD001 dataset?",
             "NASA's simulated turbofan engines run from healthy to failure. FD001: 100 training and 100 test engines, 21 sensors + "
             "3 settings, one operating condition and one fault (HPC degradation). Test engines stop before failure; RUL_FD001.txt gives the true RUL."),
            ("Why cap RUL at 125 cycles?",
             "Above ~125 cycles the engine is healthy and sensors show only noise — 180 vs 140 cycles look the same. Capping stops the "
             "model chasing that noise and focuses learning on the degradation region where maintenance decisions are made."),
            ("What features did you create and why?",
             "For each sensor: raw value, 5-cycle rolling mean (removes noise), 5-cycle std (instability) and slope (rate of change). "
             "Degradation is in the trend, not one noisy sample — the top five features were all rolling means."),
            ("Why split the data by engine and not by row?",
             "Rows of the same engine are highly correlated. A random row split puts the same engine in train and test, so the model "
             "memorises it and shows a falsely low error (<strong>data leakage</strong>). Splitting by unit keeps each engine in one set."),
            ("Which models did you compare and which was selected?",
             "Linear Regression, Random Forest and Gradient Boosting. <strong>Random Forest</strong> had the lowest validation RMSE "
             "(17.508) so it was chosen <em>before</em> looking at test data. Test result: RMSE 19.16, MAE 13.70, R² 0.787."),
            ("Explain RMSE, MAE and R².",
             "RMSE = square root of mean squared error; punishes big errors. MAE = average absolute error in cycles (13.70 means ~14 cycles "
             "off on average), easy for planners. R² = share of RUL variation explained (0.787 ≈ 79 %)."),
            ("Why is the NASA score asymmetric?",
             "Predicting a longer life than reality (late) can cause an unplanned failure, while predicting too early only costs an extra "
             "inspection. So positive errors get a larger exponential penalty (divide by 10 vs 13). Gradient Boosting scored best (1,161) on it."),
            ("Which feature was most important and what are the model's limits?",
             "<code>s4_mean5</code> (LPT outlet temperature, 0.534), linked to compressor degradation. Limits: one operating condition and "
             "fault mode only, no uncertainty estimate, does not use the full sequence shape (an LSTM could), needs retraining for other engines."),
        ],
    ),
    # ------------------------------------------------------------------ 04
    dict(
        slug="p04-digital-twin-cnc-spindle", num="04", label="Practical 04",
        title="Digital Twin Dashboard for a CNC Spindle",
        short="Digital Twin of a CNC Spindle", kind="Digital twin",
        blurb="Physics model + sensors → wear, health, RUL, advice.",
        keywords="digital twin digital shadow simulation cnc spindle thermal model residual wear observer health rul dashboard kalman",
        aim="Develop a <strong>digital-twin dashboard</strong> for a CNC spindle that maps real-time temperature, vibration and load "
            "data onto a physics-based model, estimates <strong>bearing wear</strong> and <strong>RUL</strong>, and shows health, "
            "residual and maintenance advice.",
        concepts=(
            table(["Level", "Data direction", "Example"], [
                ["Simulation", "none", "Offline FEA of a spindle"],
                ["Digital shadow", "asset → model", "Dashboard that only mirrors live temperature"],
                ["<strong>Digital twin</strong>", "asset ↔ model", "Model estimates hidden state and feeds advice back"],
            ])
            + "<p><strong>Lumped thermal model</strong> — spindle treated as one heat mass:</p>"
            + formula("C·dT/dt = Q_load + Q_friction − k(T − T_amb)\n"
                      "T(t+1) = T(t) + [6·load + 18·wear − 0.22·(T(t) − 25)] / 55      (C = 55, k = 0.22)")
            + "<p><strong>Wear observer</strong> — wear is not measured, but vibration is:</p>"
            + formula("v = 1.15 + 3.1·wear + 0.16·load\n"
                      "wear_meas = clip((v − 1.15 − 0.16·load) / 3.1, 0, 1)\n"
                      "wear ← 0.85·wear + 0.15·wear_meas        (exponential filter)")
            + "<p><strong>Each cycle:</strong> predict temperature → read sensor → residual <code>r = T_sensor − T_twin</code> → "
              "correct by 35 % of residual → update wear → <code>Health = 100(1 − wear)</code>, RUL = remaining wear ÷ wear rate. "
              "Advice “CHECK” if residual &gt; 1.2 °C.</p>"
        ),
        example=(
            flow(["Physical spindle<br><small>thermal + wear</small>", "Sensors<br><small>temp, vibration, load</small>",
                  "Digital twin<br><small>predict → correct</small>", "Twin state<br><small>health, RUL, residual</small>",
                  "Dashboard<br><small>advice + alarms</small>"])
            + "<p><strong>Run:</strong> 120 cycles, sinusoidal load 0.85 ± 0.18, seed 2026.</p>"
            + table(["Cycle", "Sensor T (°C)", "Twin T (°C)", "Residual", "Vibration (mm/s)", "Wear", "Health (%)", "RUL"], [
                ["1", "26.00", "26.06", "−0.09", "1.475", "0.009", "99.1", "156"],
                ["40", "31.17", "31.19", "−0.03", "2.066", "0.225", "77.5", "120"],
                ["80", "38.38", "38.38", "0.00", "2.803", "0.464", "53.6", "81"],
                ["100", "42.85", "42.81", "+0.06", "3.317", "0.589", "41.1", "49"],
                ["120", "47.60", "47.65", "−0.07", "3.829", "0.753", "24.7", "20"],
            ])
        ),
        results=[
            ("Final health / RUL", "24.7 % / 20 cycles"),
            ("Final advice", "STOP — schedule bearing replacement within the next shift"),
            ("Twin vs plant temperature MAE", "0.04 °C"),
            ("Residual (max / mean abs)", "0.22 °C / 0.07 °C — well below 1.2 °C check band"),
            ("Vibration alarm", "Crossed ISO 3.0 mm/s near cycle 95"),
            ("Correction gain / wear filter", "0.35 / 0.85·old + 0.15·new"),
        ],
        viva=[
            ("What is a digital twin?",
             "A virtual model of a real asset that is <strong>continuously updated with its live data</strong> and sends insight back "
             "(advice, set-points). Example: our spindle twin predicts temperature, estimates hidden bearing wear and advises STOP."),
            ("Difference between simulation, digital shadow and digital twin?",
             "Simulation: no live data. Digital shadow: data flows asset → model only (a mirror). Digital twin: two-way, asset ↔ model; "
             "the twin's estimate influences a decision. The difference is the direction of data, not model complexity."),
            ("Explain the lumped thermal model.",
             "The whole spindle is one heat mass C. Heat in = load heat (6·load) + friction heat (18·wear); heat out = k(T − ambient). "
             "Each cycle: <code>T += (6·load + 18·wear − 0.22(T − 25)) / 55</code>. More wear → more friction → hotter spindle."),
            ("Why does the twin predict before reading the sensor?",
             "Only then is the residual meaningful. If the twin copied the sensor first, the residual would always be 0 and the model "
             "would be decorative. Predict-then-correct is the basis of observers and Kalman filters."),
            ("What is the residual and what does a large positive residual mean?",
             "<code>r = T_sensor − T_twin</code>. Near 0 = model and machine agree. Persistently positive = machine hotter than expected: "
             "coolant loss, extra friction or sensor bias. Advice CHECK if r &gt; 1.2 °C. In our run max |r| was only 0.22 °C."),
            ("Why is the correction gain 0.35 and not 1.0?",
             "Gain 1.0 would copy the sensor including its noise. 0.35 corrects slowly: the twin follows the real thermal ramp but "
             "smooths out noise. It is a trade-off between responsiveness and noise rejection."),
            ("How is bearing wear estimated without a wear sensor?",
             "Vibration depends on wear and load: <code>v = 1.15 + 3.1·wear + 0.16·load</code>. Inverting it gives a noisy wear value, "
             "which is filtered (0.85 old + 0.15 new) so a single vibration spike does not jump the estimate."),
            ("How are health and RUL calculated? What was the result?",
             "Health = 100 × (1 − wear); RUL = remaining wear ÷ current wear rate. At cycle 120: wear 0.753 → health 24.7 %, "
             "RUL 20 cycles, advice STOP (below 55 % health)."),
            ("How did you validate the twin?",
             "Twin temperature MAE vs plant 0.04 °C, residual bounded (max 0.22 °C), wear rising steadily, health falling 99 % → 24.7 %, "
             "vibration alarm at ISO 3.0 mm/s near cycle 95, and advice matching the health band — all PASS."),
            ("What would a production digital twin add?",
             "Parameter identification from historical data, a Kalman filter with uncertainty, RUL confidence bands, model-drift "
             "monitoring and a real feedback channel (e.g. change coolant flow or create a CMMS work order)."),
        ],
    ),
    # ------------------------------------------------------------------ 05
    dict(
        slug="p05-edge-computing-digital-twin", num="05", label="Practical 05",
        title="Edge-Computing Digital Twin with Predictive Analytics for a Production Line",
        short="Edge-Computing Digital Twin", kind="Edge · Twin · ML",
        blurb="Local RUL inference per station, compact summaries to cloud.",
        keywords="edge computing cloud latency bandwidth digital twin production line press weld paint random forest rul oee buffer smoothing bottleneck",
        aim="Design a <strong>digital twin</strong> with an ML predictive-analytics pipeline for a simulated three-station production "
            "line, using <strong>edge computing</strong> to run inference locally and reduce data sent to the cloud.",
        concepts=(
            "<p><strong>Edge computing</strong> = processing data <em>near the machine</em> instead of in a distant cloud.</p>"
            + table(["Criterion", "Cloud inference", "Edge inference"], [
                ["Latency", "network + queue + server", "local CPU only"],
                ["Bandwidth", "raw sample every cycle", "small decision every cycle"],
                ["Availability", "depends on WAN/internet", "survives WAN loss"],
                ["Model update", "immediate, central", "staged rollout needed"],
                ["Compute", "elastic", "constrained device"],
            ])
            + "<p><strong>Rule:</strong> edge for the fast local decision; cloud for fleet-wide training, aggregation and storage.</p>"
            + "<p><strong>Line:</strong> 3 stations — <strong>Press, Weld, Paint</strong> — each with vibration, temperature, current, "
              "cycle time and defect rate. Each edge node keeps the <strong>last 8 cycles</strong>, builds mean/std/slope features, and "
              "one shared <strong>Random Forest</strong> (with a station code feature) predicts RUL capped at 80. The prediction is "
              "smoothed: <code>RUL = 0.7·old + 0.3·new</code>.</p>"
            + table(["Status", "Rule"], [["OK", "RUL &gt; 40 cycles"], ["WATCH", "20–40 cycles"], ["ALARM", "RUL &lt; 20 cycles"]])
            + formula("Line RUL = minimum RUL of all stations (bottleneck)\nOEE = Availability × Performance × Quality")
        ),
        example=(
            flow(["Rolling buffer<br><small>8 cycles</small>", "Feature builder<br><small>mean / std / slope</small>",
                  "Random Forest<br><small>RUL model</small>", "Twin state<br><small>health, RUL, status</small>",
                  "Cloud<br><small>~40 B summary → line RUL, OEE, alerts</small>"])
            + table(["Station", "RUL", "Health", "Vibration", "Status"], [
                ["Press", "28.5", "35.7 %", "4.20 mm/s", "WATCH"], ["Weld", "24.1", "30.1 %", "3.99 mm/s", "WATCH"],
                ["Paint", "25.7", "32.2 %", "3.75 mm/s", "WATCH"], ["<strong>Line</strong>", "<strong>24.1</strong>", "32.7 %", "—", "<strong>WATCH</strong>"],
            ])
            + "<p>Line RUL 24.1 = Weld's RUL (the minimum). OEE = 1.000 × 0.677 × 0.892 = <strong>0.604</strong>.</p>"
        ),
        results=[
            ("Model validation", "RMSE 12.98 cycles, MAE 8.14 cycles (96 train / 24 validation units)"),
            ("Latency", "Edge 39.79 ms vs cloud 142 ms round trip → about 3.6× faster"),
            ("Data sent", "18,935 B (summaries) vs 86,400 B (raw) → 78.1 % reduction"),
            ("Final line state (cycle 160)", "Line RUL 24.1 cycles, all stations WATCH"),
            ("OEE", "Availability 1.000 × Performance 0.677 × Quality 0.892 = 0.604"),
        ],
        viva=[
            ("What is edge computing?",
             "Processing data close to where it is produced (next to the machine) instead of sending everything to the cloud. Example: "
             "each station's edge node predicts its own RUL and sends only a ~40-byte summary."),
            ("Why run inference at the edge instead of the cloud?",
             "Decisions have deadlines. Edge avoids network + queue delay (39.79 ms vs 142 ms here, ~3.6× faster), keeps working if the "
             "internet fails, and sends less data upstream (78.1 % less)."),
            ("What are the trade-offs (disadvantages) of edge deployment?",
             "Limited compute, harder model updates (must stage a new model to every node), more devices to secure and fragmented "
             "monitoring. The cloud is still better for training on fleet data and long-term storage."),
            ("How is the work split between edge and cloud?",
             "Edge: buffer, features, RUL inference, twin state (fast local decision). Cloud: aggregate line RUL and OEE, alerts, dashboard, "
             "training and storage."),
            ("Why use an 8-cycle rolling buffer instead of the whole history?",
             "The model needs a fixed-size feature vector and the edge has limited memory. 8 cycles capture the recent trend and keep "
             "inference O(1) per cycle. Longer windows smooth more but react slower."),
            ("Why one Random Forest for all three stations?",
             "A station code is added as a feature, so one shared model learns each station's behaviour. Easier to train and deploy than "
             "three models. Validation RMSE 12.98, MAE 8.14 cycles."),
            ("Why smooth the RUL prediction?",
             "The raw prediction jumps by several cycles between samples. Smoothing <code>0.7·old + 0.3·new</code> stops a station flipping "
             "between OK and WATCH because of noise."),
            ("How is line RUL computed and why the minimum?",
             "Line RUL = minimum RUL across stations, because a serial line cannot produce more than its bottleneck. Here Weld had 24.1, so "
             "the whole line was 24.1 cycles, status WATCH."),
            ("What is OEE? What value did you get?",
             "Overall Equipment Effectiveness = Availability × Performance × Quality. Here 1.000 × 0.677 × 0.892 = <strong>0.604</strong>. "
             "OEE shows how well the line produces <em>now</em>; RUL shows how long it can keep producing."),
            ("How was the 78.1 % data reduction calculated?",
             "Raw: 180 B × 160 cycles × 3 stations = 86,400 B. Summaries: 18,935 B. Reduction = 1 − 18,935/86,400 = 78.1 %. "
             "A real vibration waveform would make the saving much larger."),
        ],
    ),
    # ------------------------------------------------------------------ 06
    dict(
        slug="p06-blockchain-traceability", num="06", label="Practical 06",
        title="Blockchain-Based Product Traceability from Raw Material to Retail",
        short="Blockchain Product Traceability", kind="Blockchain",
        blurb="Signed events, Merkle root, proof of work, tamper detection.",
        keywords="blockchain traceability supply chain hash sha-256 merkle root proof of work nonce difficulty signature hmac ecdsa smart contract chaincode state machine tamper",
        aim="Develop a <strong>blockchain-based product-traceability</strong> prototype that records a product from raw material to "
            "finished goods, enforces role-based lifecycle transitions, and <strong>detects tampering</strong> with confirmed records.",
        concepts=(
            "<p>A <strong>blockchain</strong> is an append-only chain of blocks shared by all participants. Each block stores the "
            "<strong>hash of the previous block</strong>, so changing an old record changes every later hash — tampering becomes evident.</p>"
            + table(["Block field", "Purpose"], [
                ["index", "Position in the chain"], ["timestamp", "Block creation time"],
                ["transactions", "Signed product events"], ["merkle_root", "One hash committing to all transactions"],
                ["previous_hash", "Hash of the previous block (the link)"], ["nonce", "Counter found by mining"],
                ["hash", "SHA-256 of the header"],
            ])
            + "<p><strong>Merkle root:</strong> hash pairs of transaction hashes until one root remains. "
              "<strong>Proof of work:</strong> increase the nonce until the hash starts with 3 zeros (difficulty 3 → about 16³ = 4,096 tries). "
              "<strong>Signature:</strong> each actor signs its event (HMAC-SHA256 here; ECDSA in a real system).</p>"
            + "<p><strong>Smart contract / chaincode rule:</strong> an event is accepted only if the product is in the correct previous "
              "state, the actor has the required role and the signature verifies.</p>"
            + table(["Event", "From → To", "Role"], [
                ["EXTRACT", "CREATED → RAW_MATERIAL", "SUPPLIER"], ["SMELT", "RAW_MATERIAL → STEEL", "STEEL_MILL"],
                ["FORGE", "STEEL → BILLET", "FORGE_SHOP"], ["MACHINE", "BILLET → COMPONENT", "MACHINE_SHOP"],
                ["HEAT_TREAT", "COMPONENT → TREATED", "HEAT_TREAT"], ["ASSEMBLE", "TREATED → ASSEMBLY", "ASSEMBLY"],
                ["QC_PASS", "ASSEMBLY → QC_PASSED", "QC"], ["DISPATCH", "QC_PASSED → IN_TRANSIT", "LOGISTICS"],
                ["RECEIVE", "IN_TRANSIT → DELIVERED", "RETAILER"],
            ])
        ),
        example=(
            "<p>Product <code>PUMP-2026-0042</code>: 9 signed events, 3 events per block, mined at difficulty 3.</p>"
            + table(["Block", "Transactions", "Nonce", "Hash prefix"], [
                ["0 (genesis)", "—", "794", "<code>00046631246f3d5f…</code>"],
                ["1", "EXTRACT, SMELT, FORGE", "452", "<code>000ba25f6bd178db…</code>"],
                ["2", "MACHINE, HEAT_TREAT, ASSEMBLE", "6,180", "<code>000a1d9c6325ac25…</code>"],
                ["3", "QC_PASS, DISPATCH, RECEIVE", "5,770", "<code>0002d7999cffe586…</code>"],
            ])
            + "<p><strong>Tamper test:</strong> in a copy of the chain, <code>mass_kg</code> of the first transaction in block 1 was "
              "changed from 2400 to 9999. Validation returned:</p>"
            + formula('{"detected": true, "first_error": "block 1: merkle root mismatch"}')
        ),
        results=[
            ("Chain", "4 blocks (genesis + 3), 9 transactions, difficulty 3"),
            ("Validation", "valid = true, 9/9 signatures valid, final state DELIVERED"),
            ("Tamper detection", "mass_kg 2400 → 9999 detected as “block 1: merkle root mismatch”"),
            ("Journey", "Barbil, Odisha (ore) → Bhilai (steel) → Chakan, Pune (forge … QC, dispatch) → Pune retail"),
        ],
        viva=[
            ("What is blockchain and why use it for traceability?",
             "A shared, append-only ledger where each block is linked to the previous one by its hash. All partners (supplier, factory, "
             "logistics, retailer) see the same history, and any edit is evident. It does not make data true; it makes tampering detectable."),
            ("What does a block contain?",
             "Index, timestamp, transactions, Merkle root, previous block hash, nonce and its own SHA-256 hash. The previous hash is the "
             "“chain” link."),
            ("How does hash chaining make tampering evident?",
             "Changing a transaction changes its hash → the Merkle root → the block hash. The next block still stores the old hash, so the "
             "link breaks and every later block becomes invalid."),
            ("What is a Merkle root and why use it?",
             "Transaction hashes are hashed in pairs until one root hash remains. It commits to all transactions with one value, lets you "
             "prove one transaction is in a block with only log₂n hashes, and shows which transaction changed."),
            ("What is proof of work? What difficulty did you use?",
             "Mining increases the nonce until the block hash starts with a set number of zeros. Difficulty 3 = hash starts with “000”, "
             "about 16³ = 4,096 attempts. It makes rewriting history costly, but does not prove the data is true."),
            ("Why sign transactions? HMAC vs ECDSA?",
             "The signature proves <em>who</em> created the event and that it was not altered. We used HMAC-SHA256 (shared secret, "
             "simple for a lab); a real system uses ECDSA key pairs so anyone can verify with the public key."),
            ("What is a smart contract / chaincode here?",
             "Code that enforces business rules before a transaction is accepted: correct previous state, correct role, valid signature. "
             "Example: a retailer cannot record RECEIVE before DISPATCH, and a machine shop cannot record QC_PASS."),
            ("Difference between a hash chain and a blockchain?",
             "A hash chain only links records by hash. A blockchain adds consensus (who may append), transaction validity rules and "
             "usually a Merkle tree — that makes it a multi-party ledger."),
            ("Explain your tamper demonstration.",
             "We changed <code>mass_kg</code> from 2400 to 9999 in block 1 of a copy. Validation immediately reported “block 1: merkle root "
             "mismatch”. Restoring the value made the chain valid again."),
            ("Public vs permissioned blockchain — what would you use in industry?",
             "A supply chain of known companies would use a <strong>permissioned</strong> (consortium) chain with PBFT/Raft consensus "
             "instead of energy-heavy PoW, ECDSA keys, private channels for commercial data and off-chain storage for large documents "
             "(e.g. Hyperledger Fabric)."),
        ],
    ),
    # ------------------------------------------------------------------ 07
    dict(
        slug="p07-smart-manufacturing-monitoring", num="07", label="Practical 07",
        title="End-to-End Smart-Manufacturing Monitoring with Cloud Dashboard and Anomaly Alerts",
        short="End-to-End Smart-Manufacturing Monitoring", kind="IIoT · Cloud · OEE",
        blurb="3 machines → MQTT → cloud alerts (limit + z-score) → OEE.",
        keywords="smart manufacturing monitoring cloud dashboard anomaly alert z-score threshold cooldown oee isa-95 mqtt shopfloor cnc press compressor",
        aim="Design an <strong>end-to-end smart-manufacturing monitoring</strong> solution for a simulated shop floor: IIoT telemetry, "
            "an MQTT broker, a cloud dashboard, an <strong>anomaly-alert engine</strong> and <strong>OEE</strong> reporting.",
        concepts=(
            table(["ISA-95 layer", "Role", "This practical"], [
                ["L0/L1", "Sensors and controllers", "Simulated CNC, press, compressor tags"],
                ["L2", "Supervisory monitoring", "MQTT publisher per machine"],
                ["L3", "Operations management", "Cloud monitor, alerts, OEE"],
                ["L4", "Business planning", "Dashboard for the plant manager"],
            ])
            + "<p><strong>Topic:</strong> <code>shopfloor/{machine}/telemetry</code>; the cloud subscribes to "
              "<code>shopfloor/+/telemetry</code> (port 18831), so a new machine needs no subscriber change.</p>"
            + "<p><strong>Two detectors on every message:</strong></p>"
            + steps(["<strong>Static limit</strong> — e.g. CNC vibration &gt; 2.8 mm/s, compressor pressure &lt; 6.5 bar, press temperature &gt; 62 °C.",
                     "<strong>Rolling z-score</strong> — over the last 25 samples: <code>z = (x − mean) / std</code>; alert if |z| &gt; 3.5."])
            + "<p><strong>Cooldown:</strong> at most one alert per machine every 2.5 s, to avoid an alert flood.</p>"
            + formula("OEE = Availability × Performance × Quality\n"
                      "Availability = fraction of samples in RUNNING state,  Quality = good / count")
            + table(["Machine", "Injected fault", "At sample", "Signature"], [
                ["CNC-01", "Bearing damage", "20", "Vibration ramp, temperature rise"],
                ["PRESS-02", "Motor overheating", "30", "Temperature and current rise"],
                ["COMP-03", "Air leak", "40", "Pressure drop, current rise"],
            ])
        ),
        example=(
            flow(["CNC-01, PRESS-02, COMP-03<br><small>publishers</small>", "MQTT broker<br><small>shopfloor/+/telemetry</small>",
                  "Cloud monitor<br><small>limit + z-score</small>", "Alert engine<br><small>2.5 s cooldown</small>",
                  "OEE dashboard<br><small>per machine + line</small>"])
            + table(["Machine", "Fault start", "First alert", "Delay", "Why"], [
                ["CNC-01", "20", "27", "7 samples", "vibration 2.93 &gt; 2.8"],
                ["PRESS-02", "30", "45", "15 samples", "62 °C limit far above normal 48 °C"],
                ["COMP-03", "40", "42", "2 samples", "pressure z-score 3.7 (fast drop)"],
            ])
            + table(["Machine", "Availability", "Performance", "Quality", "OEE"], [
                ["CNC-01", "0.333", "0.478", "0.972", "0.155"], ["PRESS-02", "0.500", "0.642", "0.972", "0.312"],
                ["COMP-03", "0.667", "0.806", "0.972", "0.522"], ["<strong>Line</strong>", "—", "—", "—", "<strong>0.330</strong>"],
            ])
        ),
        results=[
            ("Messages", "180 (60 samples × 3 machines, 0.18 s interval)"),
            ("Alerts", "7 deduplicated alerts; all 3 faults detected, none before injection"),
            ("First-alert delays", "CNC 7, PRESS 15, COMP 2 samples"),
            ("Line OEE", "0.330 (average of 0.155, 0.312, 0.522)"),
        ],
        viva=[
            ("What is smart manufacturing? Explain your end-to-end chain.",
             "Using connected sensors, data and analytics to monitor and improve production. Chain: machines publish telemetry over MQTT → "
             "broker → cloud monitor detects anomalies → alert engine notifies → dashboard shows machine state and OEE."),
            ("What are the ISA-95 layers?",
             "L0/L1 sensors and controllers, L2 supervisory monitoring, L3 operations management (MES, alerts, OEE), L4 business planning "
             "(ERP, manager dashboard). A sensor value is L0/L1, a KPI is L3, a production decision is L4."),
            ("Why use the topic shopfloor/+/telemetry?",
             "The machine name is one topic level, so <code>+</code> receives every machine with one subscription. Adding a new machine "
             "needs no change, and access can be controlled per machine."),
            ("What is a z-score and how is it used for anomaly detection?",
             "<code>z = (value − mean) / std</code> over the last 25 samples: how many standard deviations a value is from normal. "
             "If |z| &gt; 3.5 it is an outlier. Example: compressor pressure z-score 3.7 raised an alert 2 samples after the leak started."),
            ("Why use both static limits and z-score?",
             "A static limit catches known failures and is easy to explain (CNC vibration 2.93 &gt; 2.8). A z-score adapts to the normal band "
             "and catches a fast drift before it crosses the limit. Together they cover known and unknown faults."),
            ("What is the alert cooldown? Is it the same as debouncing?",
             "Cooldown allows max one alert per machine per 2.5 s, so one fault does not send dozens of alerts (7 alerts in total here). "
             "Debouncing needs the signal to stay abnormal for some time; cooldown only limits notification rate."),
            ("What is OEE and how did you compute it?",
             "Overall Equipment Effectiveness = Availability × Performance × Quality. Availability = share of samples RUNNING, Performance "
             "= count vs ideal count, Quality = good/count. Example CNC-01: 0.333 × 0.478 × 0.972 = 0.155."),
            ("Why is the line OEE only 0.330?",
             "All three machines were deliberately degraded and the average covers the degraded period. It shows the KPI reacts to the same "
             "events as the alerts — it is a demonstration, not a benchmark."),
            ("Why was the press detected late and the compressor early?",
             "The press limit (62 °C) is far above its normal 48 °C band, so the ramp took 15 samples to cross it. Compressor pressure fell "
             "fast relative to its normal variation, so the z-score caught it in 2 samples. Lower limits = earlier alerts but more false alarms."),
            ("Why separate the alert engine from the dashboard?",
             "The dashboard is only a display and may be closed or slow; the alert engine must run all the time. Separating them lets the "
             "same alerts go to CMMS, e-mail or SMS. Production would also add TLS, a time-series database and edge store-and-forward."),
        ],
    ),
    # ------------------------------------------------------------------ 08
    dict(
        slug="p08-digital-maturity-rami-roi", num="08", label="Practical 08",
        title="Digital-Maturity Assessment, RAMI 4.0 Risk Mapping and Transformation ROI",
        short="Digital Maturity, RAMI 4.0 and ROI", kind="Strategy · Risk · ROI",
        blurb="Maturity score, RAMI risk map, roadmap, NPV/IRR/payback.",
        keywords="digital maturity assessment transformation rami 4.0 cybersecurity risk roadmap roi npv irr payback sensitivity sme acatech impuls",
        aim="Conduct a <strong>digital-maturity assessment</strong> and prepare a <strong>transformation roadmap</strong> for a "
            "simulated manufacturing SME, including <strong>RAMI 4.0</strong> cybersecurity risk mapping, a phased plan and an "
            "<strong>ROI analysis</strong> (NPV, IRR, payback, sensitivity).",
        concepts=(
            "<p><strong>Case company (simulated):</strong> Shree Precision Components Pvt Ltd, Chakan, Pune — automotive tier-2, "
            "120 employees, ₹42 crore turnover; ERP for accounts, Excel for quality, standalone CNCs.</p>"
            + table(["Level", "Name", "Meaning"], [
                ["1", "Initial", "Ad hoc, paper-based"], ["2", "Developing", "Some tools, isolated pilots"],
                ["3", "Defined", "Documented, repeatable (<strong>target</strong>)"], ["4", "Managed", "Measured with KPIs, integrated"],
                ["5", "Optimised", "Predictive, continuously improved"],
            ])
            + "<p>8 weighted dimensions (adapted from acatech Industrie 4.0 Maturity Index and IMPULS). "
              "<code>Overall = Σ weight × score</code>; <code>Priority = weight × (3.0 − score)</code>.</p>"
            + "<p><strong>RAMI 4.0</strong> (Reference Architectural Model Industrie 4.0) has 3 axes:</p>"
            + steps(["<strong>Layers:</strong> Asset, Integration, Communication, Information, Functional, Business.",
                     "<strong>Life cycle:</strong> type and instance.",
                     "<strong>Hierarchy levels:</strong> field device, control device, station, work centre, enterprise."])
            + "<p>Risk score = <strong>Likelihood × Impact</strong>: ≥20 Critical, ≥12 High, ≥6 Medium, else Low.</p>"
            + formula("NPV = Σ (t = 0..5) (Benefit_t − Capex_t − Opex_t) / (1 + r)^t ,   r = 12 %\n"
                      "IRR = rate where NPV = 0      Payback = time until cumulative cash flow ≥ 0")
        ),
        example=(
            table(["Dimension", "Weight", "Score /5", "Priority"], [
                ["Cybersecurity and governance", "0.15", "1.60", "<strong>0.210</strong>"],
                ["Smart factory and automation", "0.20", "2.00", "<strong>0.200</strong>"],
                ["Data and connectivity", "0.15", "2.40", "0.090"],
                ["Strategy and leadership", "0.15", "3.00", "0.000"],
                ["<strong>Overall</strong>", "1.00", "<strong>2.34</strong>", "Developing"],
            ])
            + table(["ID", "Risk", "RAMI layer", "L × I", "Severity"], [
                ["R2", "Flat OT network, no DMZ to ERP", "Integration", "5 × 5 = 25", "Critical"],
                ["R1", "Legacy CNC controllers, unsupported OS", "Asset", "5 × 4 = 20", "Critical"],
                ["R3", "Modbus-TCP without authentication", "Communication", "4 × 4 = 16", "High"],
                ["R6", "Unmanaged supplier remote access", "Business", "3 × 5 = 15", "High"],
            ])
            + table(["Phase", "Months", "Name", "Capex (₹ cr)", "Run-rate benefit (₹ cr)"], [
                ["1", "0–6", "Connect and secure", "0.55", "0.45"],
                ["2", "6–18", "Visualise and predict", "0.80", "1.10"],
                ["3", "18–36", "Optimise and scale", "0.40", "1.75"],
            ])
            + table(["Year", "0", "1", "2", "3", "4", "5"], [
                ["Net cash flow", "−0.67", "−0.47", "0.58", "1.63", "1.63", "1.63"],
                ["Cumulative", "−0.67", "−1.14", "−0.56", "1.07", "2.70", "4.33"],
            ])
        ),
        results=[
            ("Maturity", "2.34 / 5 — Developing (target 3.0)"),
            ("Biggest gaps", "Cybersecurity 1.60, smart factory 2.00; strategy already 3.00"),
            ("Critical risks", "R2 flat OT/IT network (25), R1 legacy CNC controllers (20)"),
            ("Investment", "Capex ₹1.75 crore over 3 phases / 36 months"),
            ("NPV @ 12 % / IRR / Payback", "₹2.49 crore / 63.5 % / 2.34 years"),
            ("Simple 5-year ROI", "189.4 %"),
            ("Sensitivity", "NPV ₹1.57 crore at −20 % benefit, ₹3.42 crore at +20 %"),
        ],
        viva=[
            ("What is digital transformation and a digital-maturity assessment?",
             "Digital transformation = using digital technology to change how a company operates and creates value. A maturity assessment "
             "scores where the company stands today (1–5 per dimension) to decide what to fix first. Our SME scored 2.34 / 5 (Developing)."),
            ("How was the maturity score calculated?",
             "Each dimension has 4–5 questions scored 1–5; dimension score = average. Overall = Σ weight × score. Example: cybersecurity "
             "1.60 × 0.15 + smart factory 2.00 × 0.20 + … = 2.34."),
            ("Why target level 3 and not level 5?",
             "Level 3 (defined, repeatable) captures most of the value for an SME. Level 5 costs far more than it returns and would divert "
             "money from the basic connectivity and security gaps blocking progress."),
            ("How is the priority score computed?",
             "Priority = weight × gap to target (3.0 − score). Cybersecurity: 0.15 × 1.40 = 0.210 (highest). Weighting stops a low-importance "
             "dimension with a big gap from outranking an important one."),
            ("What is RAMI 4.0?",
             "Reference Architectural Model Industrie 4.0 — a 3-D model: <strong>6 layers</strong> (Asset, Integration, Communication, "
             "Information, Functional, Business), <strong>life cycle</strong> (type/instance) and <strong>hierarchy levels</strong> "
             "(field device → enterprise). It gives a common language to place each risk."),
            ("How did you map and score cyber risks?",
             "Each risk is placed on a RAMI layer and scored Likelihood × Impact. Example: flat OT network with no DMZ = Integration layer, "
             "5 × 5 = 25 → Critical; plain Modbus-TCP = Communication layer, 16 → High."),
            ("Explain the roadmap. Why is security in Phase 1?",
             "Phase 1 (0–6 m) connect and secure, Phase 2 (6–18 m) visualise and predict, Phase 3 (18–36 m) optimise and scale. Security first "
             "because an unsegmented network makes every newly connected machine an extra attack path."),
            ("What is NPV and why discount at 12 %?",
             "Net Present Value = sum of yearly net cash flows discounted to today. Positive NPV = project creates value. 12 % reflects project "
             "risk (adoption, technology), not just loan cost; it is a common hurdle rate for Indian SMEs. Our NPV = ₹2.49 crore."),
            ("What are IRR and payback? What did you get?",
             "IRR = discount rate where NPV becomes zero → 63.5 % (far above 12 %). Payback = time until cumulative cash turns positive: "
             "−0.56 at year 2, +1.07 at year 3 → 2 + 0.56/1.63 = <strong>2.34 years</strong>."),
            ("What is sensitivity analysis and what could make the ROI fail?",
             "Re-calculate NPV with benefits ±20 %: ₹1.57 crore (−20 %) to ₹3.42 crore (+20 %) — still positive, so the case is robust. "
             "Risks: lower OEE baseline, delayed connectivity, a cyber incident during rollout, or a customer price cut."),
        ],
    ),
]
