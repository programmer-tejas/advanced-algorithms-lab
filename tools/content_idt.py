"""Industry 4.0 and Digital Transformation (IDT) lab: viva questions only.

Source: IDT laboratory manual, Practicals 01-08. Numbers in the examples are
copied from the manual's sample runs. Each viva entry is (question, answer, example).
Edit here, then run `python3 tools/build.py`.
"""

SUBJECT = dict(
    title="Industry 4.0 and Digital Transformation Lab",
    short="IDT",
    subtitle="Viva Questions &amp; Answers",
    note="8 practicals from the lab manual · Top 10 viva questions each · Easy answers with an example for every question",
)

PRACTICALS = [
    # ------------------------------------------------------------------ 01
    dict(
        slug="p01-iiot-mqtt-sensor-network", num="01", label="Practical 01",
        title="IIoT Sensor Network over MQTT with Real-Time Visualisation",
        short="IIoT Sensor Network over MQTT", kind="IIoT · MQTT",
        blurb="Sensor → MQTT broker → live dashboard with alarms.",
        keywords="iiot mqtt broker publish subscribe qos retain last will lwt topic wildcard hysteresis dashboard sensor dht22",
        viva=[
            ("What is IIoT? Name its layers.",
             "IIoT means <strong>Industrial Internet of Things</strong>. Machines and sensors in a factory are connected to a "
             "network so their data reaches the people and software that take decisions. It has four layers: "
             "<strong>Sensing</strong> (the sensor measures), <strong>Network</strong> (the data is carried), "
             "<strong>Platform</strong> (a broker routes the data) and <strong>Application</strong> (a dashboard shows it and raises alarms).",
             "A DHT22 sensor measures temperature (sensing), sends it over MQTT (network) to a broker (platform), and a Python "
             "dashboard shows it and raises an alarm above 32 °C (application)."),
            ("What is MQTT and how does publish/subscribe work?",
             "MQTT (Message Queuing Telemetry Transport) is a light messaging protocol made for small devices and weak networks. "
             "The sender <strong>publishes</strong> a message on a <strong>topic</strong>. A central server called the "
             "<strong>broker</strong> passes it to everyone who has <strong>subscribed</strong> to that topic. The sender and "
             "receiver never talk to each other directly.",
             "It works like a WhatsApp group: the sensor posts to the group <code>factory/line-1/zone-a/temperature</code>, the broker "
             "is the group server, and the dashboard is a member who receives every post."),
            ("Why is MQTT preferred over HTTP for shop-floor data?",
             "HTTP works by request and reply: every reading needs a new request with large headers, and the server must be "
             "contacted directly. MQTT keeps <strong>one connection open</strong>, its fixed header is only <strong>2 bytes</strong>, "
             "and the broker handles delivery. So it uses less bandwidth and keeps working on weak links (with QoS and Last Will).",
             "A sensor sending one reading every second sends 86,400 readings a day. With MQTT these are tiny messages on one open "
             "connection; with HTTP each one would be a full request."),
            ("What are QoS 0, 1 and 2? Which did you use and why?",
             "QoS (Quality of Service) is the delivery guarantee. <strong>QoS 0</strong> = at most once: sent once, may be lost. "
             "<strong>QoS 1</strong> = at least once: sent again until the broker confirms (PUBACK), so a duplicate is possible. "
             "<strong>QoS 2</strong> = exactly once: a 4-step handshake, slowest. We used <strong>QoS 1</strong>, because losing a "
             "reading is worse than getting it twice, and the <code>seq</code> number lets us remove duplicates.",
             "QoS 0 is like normal post, QoS 1 is a courier who keeps coming back until you sign (you may get it twice), and QoS 2 is "
             "registered post with full tracking (exactly once, but slow)."),
            ("What is a topic? What do the wildcards + and # mean?",
             "A topic is the address of a message, written like a folder path with <code>/</code>. The wildcard <code>+</code> matches "
             "exactly <strong>one</strong> level; <code>#</code> matches <strong>all</strong> levels below it.",
             "<code>factory/line-1/zone-a/+</code> receives zone A's temperature, humidity and status only. "
             "<code>factory/#</code> would receive every message from the whole factory."),
            ("What does the retained flag do?",
             "Normally the broker forgets a message after delivering it. With the <strong>retain</strong> flag, the broker keeps the "
             "last message of that topic and gives it immediately to any new subscriber. We retain only the <strong>status</strong> "
             "topic, not measurements, because an old reading would look like a current one.",
             "A dashboard opened late immediately sees <code>{\"state\": \"online\"}</code>, even though the sensor sent it minutes ago."),
            ("What is Last Will and Testament (LWT)?",
             "When a client connects, it gives the broker a “will” message. If the client dies suddenly (power cut, crash, or it "
             "misses the 15 s keep-alive), the broker publishes the will on its behalf. If the client disconnects properly, the will "
             "is thrown away.",
             "Our sensor's will is <code>{\"state\": \"offline\"}</code>. When we killed it with SIGKILL, the broker told the dashboard "
             "“offline”."),
            ("What is hysteresis in alarms and why is it needed?",
             "Hysteresis means using <strong>two levels</strong>: one to switch the alarm ON and a lower one to switch it OFF. With a "
             "single limit, a value hovering near the limit makes the alarm flicker on and off (called chatter).",
             "Alarm ON above <strong>32 °C</strong>, OFF only below <strong>31 °C</strong> — like an AC that starts cooling at 26 °C but "
             "stops only at 24 °C. In our run several readings were above 32 °C, but only <strong>one</strong> alarm was raised."),
            ("Why did 30 samples produce 60 messages?",
             "Each sample has two values, temperature and humidity, and each value is published on its own topic. So 30 samples × 2 "
             "= 60 messages. Separate topics let an application subscribe only to what it needs.",
             "A cooling-control app can subscribe only to <code>.../temperature</code> and never receive humidity data."),
            ("What was the result? Why did humidity not raise an alarm?",
             "The dashboard received 60 messages and raised exactly <strong>one alarm: temperature 32.40 °C at sample 26</strong>. "
             "Final state: temperature ALARM, humidity NORMAL. The injected fault (a blocked filter) heats the cabinet, and heating "
             "<em>lowers</em> humidity, so humidity stayed below its 68 % limit.",
             "Temperature rose from 28.10 °C to 33.34 °C while humidity fell from 60.37 % to 55.27 %."),
        ],
    ),
    # ------------------------------------------------------------------ 02
    dict(
        slug="p02-plc-ladder-logic", num="02", label="Practical 02",
        title="PLC Ladder Logic for a Conveyor and a Traffic Light",
        short="PLC Ladder Logic", kind="Automation · PLC",
        blurb="Scan cycle, seal-in, TON timer, SET/RESET, interlocks.",
        keywords="plc ladder logic scan cycle seal-in holding circuit normally open closed no nc coil set reset ton timer conveyor traffic light iec 61131 openplc",
        viva=[
            ("What is a PLC?",
             "A <strong>Programmable Logic Controller</strong> is a rugged industrial computer that controls machines. It reads "
             "inputs (buttons, sensors), runs a control program and switches outputs (motors, lamps, valves). It is built to work "
             "reliably for years in dust, heat and electrical noise.",
             "In our practical the PLC starts and stops a conveyor motor and runs a traffic light."),
            ("What is the PLC scan cycle and why does it matter?",
             "A PLC works in a repeating loop: <strong>(1) read all inputs → (2) solve the program top to bottom → (3) write all "
             "outputs</strong>. One loop is one scan. The program always works on a fixed snapshot of the inputs, so its behaviour "
             "is predictable, and the scan time decides how quickly outputs react.",
             "Our scan time is <strong>50 ms</strong>, so a button press is noticed within 50 ms."),
            ("What is ladder logic? Explain NO contact, NC contact and coil.",
             "Ladder logic is a graphical PLC language that looks like relay wiring: two side rails with horizontal “rungs”. A "
             "<strong>NO</strong> (normally open) contact passes power when its input is ON. An <strong>NC</strong> (normally "
             "closed) contact passes power when its input is OFF. A <strong>coil</strong> is the output; it turns ON when its rung "
             "has power. Ladder is one of the IEC 61131-3 PLC languages.",
             "Rung: Start (NO) → Stop (NC) → Motor (coil). Pressing Start powers the motor; pressing Stop breaks the path."),
            ("What is a seal-in (holding) circuit?",
             "The motor's own contact is placed <strong>in parallel with the Start button</strong>. Once the motor turns ON, its "
             "contact keeps the rung powered even after Start is released. Stop, E-stop or a jam break the path and stop it.",
             "Without seal-in the motor runs only while you hold Start (like a doorbell); with seal-in one press keeps it running "
             "(like a light switch). In our run Start was released at 0.90 s and the motor kept running."),
            ("Why are Stop and Emergency Stop wired normally-closed?",
             "For safety, called <strong>fail-safe</strong> wiring. An NC stop circuit carries current all the time. If a wire "
             "breaks or power is lost, the current stops and so does the machine. With an NO Stop, a broken wire would mean pressing "
             "Stop does nothing — dangerous.",
             "If the E-stop cable is cut by accident, the conveyor stops immediately instead of running out of control."),
            ("How does a TON timer work? Why use it for the jam sensor?",
             "TON (Timer On-Delay) starts counting when its rung turns ON. If the rung stays ON for the preset time, the timer's "
             "<strong>done bit</strong> turns ON. If the rung turns OFF earlier, the timer resets to zero. So it ignores short glitches.",
             "The jam sensor must stay ON for <strong>0.5 s</strong> (10 scans of 50 ms). A box passing by quickly is ignored, but "
             "a real jam starting at 3.0 s stopped the motor at 3.45 s."),
            ("What is the difference between a normal coil and SET/RESET coils?",
             "A normal coil follows its rung every scan: rung ON → output ON, rung OFF → output OFF. A <strong>SET</strong> coil "
             "turns a bit ON and keeps it ON (a latch) even after the rung goes OFF; only a <strong>RESET</strong> coil turns it OFF.",
             "The jam bit is SET by the timer and stays ON (alarm and horn keep going) even after the jam clears at 3.70 s, until "
             "the operator presses Stop at 6.00 s, which RESETs it."),
            ("How does the traffic light work, and how do you make sure only one lamp is ON?",
             "Each colour is a separate bit with its own timer: <strong>RED 6 s → GREEN 5 s → AMBER 2 s → RED</strong>. When a "
             "timer finishes, the same contact SETs the next colour and RESETs the current one in the same scan, so two lamps are "
             "never ON together. We checked every scan that at most one lamp was ON.",
             "RED from 0.5 s, GREEN at 6.5 s, AMBER at 11.5 s, RED again at 13.5 s; Stop at 18 s turns all lamps off."),
            ("Why does rung order matter?",
             "The PLC solves rungs from top to bottom, and a later rung sees what earlier rungs did in the same scan. So safety rungs "
             "must come first. If the motor rung came before the jam rung, for one scan the motor could be ON while the alarm is ON.",
             "We solve jam timer → jam latch → motor. So at 3.45 s the jam is latched and the motor goes OFF in the same scan."),
            ("Why did you simulate the PLC in Python? How does it map to a real PLC?",
             "We had no physical PLC, so we wrote a small PLC engine in Python with a fixed 50 ms scan, contacts, coils and timers, "
             "and recorded every scan to a CSV file. Every rung maps one-to-one to a real PLC (OpenPLC ladder editor or IEC 61131-3 "
             "Structured Text), so the same logic can be loaded onto hardware.",
             "Our rung <code>(Start OR Motor) AND NOT Stop AND NOT EStop AND NOT JamLatched → Motor</code> can be drawn the same "
             "way in OpenPLC or on a Siemens S7-1200."),
        ],
    ),
    # ------------------------------------------------------------------ 03
    dict(
        slug="p03-predictive-maintenance-cmapss", num="03", label="Practical 03",
        title="Predictive Maintenance on NASA C-MAPSS with Machine Learning",
        short="Predictive Maintenance (NASA C-MAPSS)", kind="AI/ML · RUL",
        blurb="Predict remaining useful life of turbofan engines.",
        keywords="predictive maintenance nasa cmapss c-mapss fd001 rul remaining useful life machine learning random forest gradient boosting linear regression rmse mae r2 nasa score leakage feature engineering",
        viva=[
            ("What is predictive maintenance? How is it different from preventive maintenance?",
             "<strong>Reactive</strong> maintenance repairs after a breakdown. <strong>Preventive</strong> maintenance services on a "
             "fixed schedule, even if the machine is fine. <strong>Predictive</strong> maintenance uses sensor data and machine "
             "learning to predict when the machine will fail and services it just before that. It avoids both sudden breakdowns and "
             "unnecessary work.",
             "Like changing a car's oil when a sensor says it has degraded, instead of every 5,000 km or after the engine seizes. "
             "Here we predict how many cycles a jet engine has left."),
            ("What is RUL and why is it a regression problem?",
             "RUL = <strong>Remaining Useful Life</strong>, the number of cycles a machine can still run before it fails. It is a "
             "number, so we use <strong>regression</strong>, which predicts numbers. Classification would only say “healthy” or "
             "“faulty” and lose how much time is left, which is what the planner needs.",
             "Engine 4: true RUL 82 cycles, our model predicted 84.6, so the planner knows to schedule maintenance in about 80 cycles."),
            ("What is the NASA C-MAPSS FD001 dataset?",
             "A NASA dataset of simulated aircraft turbofan engines, each run from new until failure. FD001 has <strong>100 "
             "training engines</strong> (20,631 rows) and <strong>100 test engines</strong> (13,096 rows). Each row is one cycle with "
             "3 settings and 21 sensor readings. It has one operating condition and one fault: high-pressure compressor (HPC) wear. "
             "Test engines stop before failure, and a separate file gives their true RUL.",
             "Test engine 3 stops with 69 cycles of life left; the model must predict that 69 from its sensor history."),
            ("Why did you cap RUL at 125 cycles?",
             "A new engine looks the same whether it has 180 or 140 cycles left; the sensors show only noise. So any RUL above 125 "
             "is treated as 125. This makes the model focus on the stage where the engine actually starts wearing out, which is where "
             "maintenance decisions are made.",
             "An engine with a true RUL of 200 is labelled 125; one with 60 stays 60."),
            ("What features did you create and why?",
             "A single sensor reading is noisy, but wear shows up as a trend. For each sensor we added: the <strong>mean of the last 5 "
             "cycles</strong> (smooths noise), the <strong>standard deviation of the last 5</strong> (how unstable it is) and the "
             "<strong>slope</strong> = this reading − previous reading (how fast it is changing). These are computed separately for "
             "each engine.",
             "<code>s4_mean5</code> (5-cycle average of sensor 4, the LPT outlet temperature) was the most important feature "
             "(importance 0.534). The top five features were all 5-cycle averages."),
            ("Why split the data by engine and not by row?",
             "Rows from the same engine are very similar. If rows are split randomly, the same engine appears in both training and "
             "testing, so the model “remembers” it and the score looks better than it really is. This is called <strong>data "
             "leakage</strong>. So whole engines go to one side: 80 for training, 20 for validation.",
             "It is like a student who has already seen the exact exam questions: high marks, but no real learning."),
            ("Which models did you compare, and which one was selected?",
             "Linear Regression (simple baseline), Random Forest and Gradient Boosting. <strong>Random Forest</strong> had the lowest "
             "validation RMSE (17.508), so it was chosen <em>before</em> looking at the test data. On the test set it scored "
             "RMSE 19.16, MAE 13.70 and R² 0.787.",
             "Linear Regression was clearly worse (test RMSE 21.93); Random Forest and Gradient Boosting were very close (19.16 vs 19.11)."),
            ("Explain RMSE, MAE and R².",
             "<strong>MAE</strong> = the average size of the error. <strong>RMSE</strong> = the square root of the average squared "
             "error; it punishes big mistakes more. <strong>R²</strong> = how much of the variation the model explains "
             "(1 = perfect, 0 = useless).",
             "MAE 13.70 means predictions are about 14 cycles off on average. R² 0.787 means the model explains about 79 % of the "
             "variation in RUL."),
            ("Why is the NASA score asymmetric?",
             "Predicting <strong>too late</strong> (saying the engine has more life than it really has) is dangerous, because it may "
             "fail in service. Predicting <strong>too early</strong> only wastes an inspection. So the NASA score punishes late "
             "predictions more (the error is divided by 10 instead of 13 inside the exponential). A lower score is better.",
             "Engine 2: true 98, predicted 123, so 25 cycles too late (risky). Engine 3: true 69, predicted 44, too early (safe but "
             "costly). Gradient Boosting had the best NASA score (1,161) against Random Forest's 1,698."),
            ("What are the limitations of your model?",
             "It is trained on only one operating condition and one fault type, it gives no confidence range, it looks at short "
             "5-cycle windows instead of the whole history, and it must be retrained for other engines. So it is good for deciding "
             "<em>which engine to inspect first</em>, not for shutting down an engine on its own.",
             "Next steps would be an LSTM (deep learning on the full sequence) or prediction intervals such as “RUL 80 ± 15 cycles”."),
        ],
    ),
    # ------------------------------------------------------------------ 04
    dict(
        slug="p04-digital-twin-cnc-spindle", num="04", label="Practical 04",
        title="Digital Twin Dashboard for a CNC Spindle",
        short="Digital Twin of a CNC Spindle", kind="Digital twin",
        blurb="Physics model + sensors → wear, health, RUL, advice.",
        keywords="digital twin digital shadow simulation cnc spindle thermal model residual wear observer health rul dashboard kalman filter",
        viva=[
            ("What is a digital twin?",
             "A digital twin is a <strong>virtual copy of a real machine</strong> that is kept updated with live sensor data and "
             "gives useful information back, such as health, remaining life or advice. It can even show things that cannot be "
             "measured directly.",
             "Our CNC spindle twin reads temperature, vibration and load, estimates the hidden bearing wear, and finally advised "
             "“STOP — replace the bearing within the next shift”."),
            ("What is the difference between a simulation, a digital shadow and a digital twin?",
             "A <strong>simulation</strong> is a model with no live data. A <strong>digital shadow</strong> receives live data from "
             "the machine but sends nothing back (a one-way mirror). A <strong>digital twin</strong> is two-way: it also sends "
             "advice, decisions or set-points back to the machine.",
             "Simulation = an offline stress analysis of the spindle. Shadow = a screen that shows live temperature. Twin = our "
             "model that estimates wear and tells the operator to stop."),
            ("Explain the lumped thermal model.",
             "We treat the whole spindle as <strong>one block of metal with one temperature</strong>. Heat comes in from the cutting "
             "load and from bearing friction; heat goes out to the surrounding air. Each cycle: new temperature = old temperature + "
             "(heat in − heat out) ÷ 55. More wear means more friction, so the spindle gets hotter.",
             "<code>T(next) = T + (6·load + 18·wear − 0.22·(T − 25)) / 55</code>, where 25 °C is the room temperature."),
            ("Why does the twin predict before reading the sensor?",
             "The twin first predicts the temperature with its own model, then compares the prediction with the sensor. The "
             "difference shows whether something is wrong. If it simply copied the sensor first, the difference would always be "
             "zero and the model would be useless. This “predict, then correct” idea is the basis of the Kalman filter.",
             "At cycle 100 the difference between sensor and prediction was only +0.06 °C, so the machine and the model agreed."),
            ("What is the residual and what does a large residual mean?",
             "Residual = sensor temperature − twin's predicted temperature. Near zero means the machine behaves as the model "
             "expects. A large positive residual means the machine is <strong>hotter than expected</strong>: a coolant problem, "
             "extra friction or a faulty sensor. The dashboard shows “CHECK” if the residual goes above 1.2 °C.",
             "In our run the largest residual was only 0.22 °C (average 0.07 °C), so no CHECK was raised."),
            ("Why is the correction gain 0.35 and not 1.0?",
             "After comparing, the twin moves only <strong>35 %</strong> of the way towards the sensor value. A gain of 1.0 would copy "
             "the sensor completely, including its noise. 0.35 lets the twin follow the real heating trend but ignore random jumps.",
             "If the twin predicts 40.0 °C and the sensor says 41.0 °C, the twin updates to 40.35 °C, not 41.0 °C."),
            ("How is bearing wear estimated without a wear sensor?",
             "Wear cannot be measured directly, but vibration increases with wear: <code>v = 1.15 + 3.1·wear + 0.16·load</code>. We "
             "rearrange this formula to calculate wear from the measured vibration.",
             "Vibration 3.0 mm/s at load 0.85: wear = (3.0 − 1.15 − 0.136) / 3.1 = 0.55, so the bearing is about 55 % worn."),
            ("Why do you filter the wear estimate?",
             "Vibration sometimes spikes for a moment (for example, a tool impact). To avoid jumping on a single spike, the new wear "
             "estimate = <strong>85 % of the old estimate + 15 % of the new measurement</strong> (an exponential filter). The "
             "estimate moves smoothly but still follows the real trend.",
             "Old wear 0.50 and a spike gives a measured wear of 0.90: new estimate = 0.85 × 0.50 + 0.15 × 0.90 = 0.56, not 0.90."),
            ("How are health and RUL calculated? What was the final result?",
             "Health = 100 × (1 − wear). RUL = remaining wear ÷ how fast the wear is growing. The advice depends on health; below "
             "55 % the advice is STOP.",
             "At cycle 120: wear 0.753 → health = 100 × 0.247 = <strong>24.7 %</strong>, RUL = <strong>20 cycles</strong>, advice "
             "<strong>STOP</strong>. Vibration crossed the ISO 3.0 mm/s alarm near cycle 95."),
            ("What would a real (production) digital twin add?",
             "Model parameters tuned from real machine history, a Kalman filter with uncertainty, a confidence range on RUL, alerts "
             "when the model drifts away from the machine, and a real feedback channel that acts on the machine.",
             "Automatically reduce the feed rate or increase coolant flow, or create a maintenance work order in the CMMS when "
             "health falls below 55 %."),
        ],
    ),
    # ------------------------------------------------------------------ 05
    dict(
        slug="p05-edge-computing-digital-twin", num="05", label="Practical 05",
        title="Edge-Computing Digital Twin with Predictive Analytics for a Production Line",
        short="Edge-Computing Digital Twin", kind="Edge · Twin · ML",
        blurb="Local RUL inference per station, compact summaries to cloud.",
        keywords="edge computing cloud latency bandwidth digital twin production line press weld paint random forest rul oee buffer smoothing bottleneck",
        viva=[
            ("What is edge computing?",
             "Edge computing means processing data <strong>near the machine</strong>, on a small local computer, instead of sending "
             "everything to a distant cloud server. Only the result is sent to the cloud.",
             "Each station (Press, Weld, Paint) has its own edge node that predicts its RUL locally and sends only a ~40-byte summary "
             "such as station, cycle, RUL and status."),
            ("Why run the prediction at the edge instead of the cloud?",
             "It is <strong>faster</strong> (no internet delay), it <strong>keeps working if the internet fails</strong>, and it "
             "<strong>sends less data</strong> because only summaries go up.",
             "An edge decision took 39.79 ms against a 142 ms cloud round trip (about 3.6× faster), and the data sent fell by 78.1 %."),
            ("What are the disadvantages of edge computing?",
             "Edge devices have limited power and memory, updating the ML model on many devices is harder, more devices need to be "
             "secured, and monitoring is spread out. Training on data from all factories is still easier in the cloud.",
             "If we improve the RUL model, it must be tested and copied to all three station nodes, instead of updating one cloud server."),
            ("What does the edge do and what does the cloud do?",
             "<strong>Edge:</strong> collect sensor data, keep recent history, compute features, predict RUL and update the twin "
             "status (fast local decisions). <strong>Cloud:</strong> combine all stations, calculate line RUL and OEE, send alerts, "
             "show the dashboard, store history and retrain models.",
             "The Weld node decides “RUL 24.1, WATCH”; the cloud combines the three stations and shows “Line RUL 24.1, OEE 0.604”."),
            ("Why keep only the last 8 cycles in the buffer?",
             "8 cycles are enough to see the recent trend (mean, standard deviation, slope), the memory stays small and fixed, and "
             "prediction stays fast. A longer window would be smoother but would react more slowly.",
             "At cycle 100 the buffer holds cycles 93–100; when cycle 101 arrives, cycle 93 is dropped."),
            ("Why one Random Forest model for all three stations?",
             "Instead of three separate models, one Random Forest is trained on all stations with an extra input, the "
             "<strong>station code</strong> (a number for each station, e.g. Press = 0, Weld = 1, Paint = 2). The model learns each "
             "station's differences, and only one model has to be maintained.",
             "Validation RMSE 12.98 cycles and MAE 8.14 cycles, which is accurate enough to separate OK, WATCH and ALARM."),
            ("Why do you smooth the RUL prediction?",
             "Raw predictions jump by several cycles from one sample to the next because of noise. We smooth them: "
             "<strong>new RUL = 70 % old + 30 % new</strong>. This stops the status from flickering between OK and WATCH.",
             "Old RUL 42, new raw prediction 36: smoothed = 0.7 × 42 + 0.3 × 36 = 40.2, so the status stays OK instead of suddenly "
             "dropping to WATCH."),
            ("What are the status bands, and how is line RUL calculated?",
             "<strong>OK</strong> if RUL &gt; 40, <strong>WATCH</strong> if 20–40, <strong>ALARM</strong> if below 20. Line RUL = the "
             "<strong>smallest</strong> RUL of all stations, because in a serial line, if one station stops, the whole line stops "
             "(the bottleneck).",
             "Press 28.5, Weld 24.1, Paint 25.7 → Line RUL = 24.1 → WATCH."),
            ("What is OEE? What value did you get?",
             "OEE = <strong>Overall Equipment Effectiveness</strong> = Availability × Performance × Quality. Availability = was it "
             "running, Performance = how fast compared with ideal, Quality = share of good parts. OEE shows how well the line is "
             "producing <em>now</em>; RUL shows how long it can keep producing.",
             "1.000 × 0.677 × 0.892 = <strong>0.604</strong>, i.e. the line is about 60 % effective."),
            ("How did you calculate the 78.1 % data reduction?",
             "Without the edge, each station would send a raw sample of about 180 bytes every cycle. With the edge, it sends only a "
             "small summary. We compare the total bytes.",
             "Raw = 180 B × 160 cycles × 3 stations = 86,400 B. Summaries = 18,935 B. Saving = 1 − 18,935 / 86,400 = <strong>78.1 %</strong>."),
        ],
    ),
    # ------------------------------------------------------------------ 06
    dict(
        slug="p06-blockchain-traceability", num="06", label="Practical 06",
        title="Blockchain-Based Product Traceability from Raw Material to Retail",
        short="Blockchain Product Traceability", kind="Blockchain",
        blurb="Signed events, Merkle root, proof of work, tamper detection.",
        keywords="blockchain traceability supply chain hash sha-256 merkle root proof of work nonce difficulty signature hmac ecdsa smart contract chaincode state machine tamper permissioned",
        viva=[
            ("What is blockchain and why use it for traceability?",
             "A blockchain is a <strong>shared digital record book</strong> where records are added in blocks, and each block is "
             "linked to the previous one by a hash. Once written, any change to old data is easily detected. Every partner has the "
             "same copy, so no single company can secretly edit the history.",
             "Our pump <code>PUMP-2026-0042</code> is tracked from iron ore in Odisha to steel, forging, machining, QC, dispatch and "
             "delivery to a Pune retailer: 9 events, all on the chain."),
            ("What does a block contain?",
             "Index (position), timestamp, transactions (the events), <strong>Merkle root</strong> (one hash of all transactions), "
             "the <strong>previous block's hash</strong>, a <strong>nonce</strong> (the number found by mining) and the block's own "
             "SHA-256 hash.",
             "Block 1 holds the EXTRACT, SMELT and FORGE events, its nonce is 452, and its hash starts with <code>000ba25f…</code>."),
            ("How does hash chaining make tampering evident?",
             "A hash is a fingerprint of data: change one character and the hash changes completely. Each block stores the previous "
             "block's hash. If someone edits an old block, its hash changes and no longer matches what the next block stored, so the "
             "chain breaks.",
             "It is like a numbered, sealed register: if one page is changed, the seal number written on the next page no longer "
             "matches, so the change is obvious."),
            ("What is a Merkle root and why is it used?",
             "Transaction hashes are paired and hashed again and again until one final hash remains: the Merkle root. It represents "
             "all transactions with one value, and any change to any transaction changes the root. It also lets you prove that one "
             "transaction is in a block using only a few hashes (log₂ n).",
             "Four transactions A, B, C, D → hash(AB) and hash(CD) → hash(ABCD) = Merkle root. Change C and the root changes."),
            ("What is proof of work? What difficulty did you use?",
             "Mining means trying nonce values 0, 1, 2… until the block's hash starts with a required number of zeros. It takes "
             "effort to find but is instant to check, which makes rewriting history expensive. Difficulty 3 means the hash must start "
             "with <code>000</code>, which takes about 16³ = 4,096 tries on average.",
             "Block 2 needed 6,180 tries but block 1 only 452; it depends on luck."),
            ("Why are transactions signed? HMAC vs ECDSA?",
             "A digital signature proves <strong>who</strong> created a transaction and that it was <strong>not changed</strong> "
             "later. <strong>HMAC-SHA256</strong> uses a shared secret key (simple, good for a lab). <strong>ECDSA</strong> signs with "
             "a private key, and anyone can verify it with the public key; real blockchains use it.",
             "Only OdishaOreCo can sign the EXTRACT event; if anyone edits it later, the signature check fails."),
            ("What is a smart contract (chaincode) in your practical?",
             "A smart contract (called chaincode in Hyperledger Fabric) is code that automatically checks rules before a transaction "
             "is accepted. Our rules: the product must be in the right previous state, the actor must have the right role, and the "
             "signature must be valid. The product's life is a fixed sequence of 9 states.",
             "A retailer cannot record RECEIVE before Logistics records DISPATCH, and a machine shop cannot record QC_PASS; the "
             "contract rejects both."),
            ("What is the difference between a hash chain and a blockchain?",
             "A hash chain only links records using hashes. A blockchain adds rules for who may add blocks (consensus), rules for "
             "valid transactions, and usually a Merkle tree for grouping them. So a blockchain is a hash chain plus agreement among "
             "many parties.",
             "A personal log file protected with hashes is a hash chain; Bitcoin or a Hyperledger Fabric network, where many parties "
             "agree on each block, is a blockchain."),
            ("Explain your tamper test.",
             "We copied the chain and changed one value in block 1, then ran validation. Validation recalculates every hash and "
             "immediately found the mismatch. When we restored the value, the chain was valid again.",
             "<code>mass_kg</code> changed from 2400 to 9999 → result: <code>\"block 1: merkle root mismatch\"</code>."),
            ("Public vs permissioned blockchain: which would you use in industry?",
             "In a <strong>public</strong> blockchain anyone can join and mine (Bitcoin, Ethereum). In a <strong>permissioned</strong> "
             "blockchain only approved, known companies can join. A supply chain would use a permissioned chain with fast agreement "
             "methods like PBFT or Raft instead of energy-heavy proof of work, plus ECDSA keys, private data channels and large "
             "files stored off-chain.",
             "A Hyperledger Fabric network shared by the supplier, steel mill, factory, logistics company and retailer."),
        ],
    ),
    # ------------------------------------------------------------------ 07
    dict(
        slug="p07-smart-manufacturing-monitoring", num="07", label="Practical 07",
        title="End-to-End Smart-Manufacturing Monitoring with Cloud Dashboard and Anomaly Alerts",
        short="End-to-End Smart-Manufacturing Monitoring", kind="IIoT · Cloud · OEE",
        blurb="3 machines → MQTT → cloud alerts (limit + z-score) → OEE.",
        keywords="smart manufacturing monitoring cloud dashboard anomaly alert z-score threshold limit cooldown debounce oee isa-95 mqtt shopfloor cnc press compressor",
        viva=[
            ("What is smart manufacturing? Explain your end-to-end system.",
             "Smart manufacturing means using connected sensors, data and software to <strong>monitor and improve production in "
             "real time</strong>. Our chain: machines send sensor data over MQTT → broker → a cloud monitor checks for problems → "
             "an alert engine notifies → a dashboard shows machine status and OEE.",
             "CNC-01, PRESS-02 and COMP-03 sent 180 messages; the cloud raised 7 alerts and showed line OEE 0.330."),
            ("What are the ISA-95 levels?",
             "ISA-95 is a standard that divides a factory's systems into levels: <strong>L0/L1</strong> sensors and controllers, "
             "<strong>L2</strong> supervisory monitoring (SCADA), <strong>L3</strong> operations management (MES), "
             "<strong>L4</strong> business planning (ERP).",
             "A vibration reading is L0/L1, OEE is L3, and a decision to buy a new machine is L4."),
            ("Why use the topic shopfloor/+/telemetry?",
             "Each machine publishes on <code>shopfloor/&lt;machine name&gt;/telemetry</code>. The cloud subscribes once to "
             "<code>shopfloor/+/telemetry</code>, where <code>+</code> matches any single machine name, so a new machine is picked "
             "up automatically.",
             "Adding a new machine “LATHE-04” that publishes to <code>shopfloor/LATHE-04/telemetry</code> needs no change in the cloud."),
            ("What is a z-score and how did you use it?",
             "<code>z = (value − average) ÷ standard deviation</code>. It tells how many “steps of normal variation” a value is away "
             "from normal. We use the last 25 samples; if |z| is more than <strong>3.5</strong>, the value is unusual and an alert "
             "is raised.",
             "Compressor pressure dropped fast after the air leak; z-score 3.7 &gt; 3.5 raised an alert just 2 samples after the fault started."),
            ("Why use both fixed limits and the z-score?",
             "A fixed limit catches known dangerous levels and is easy for operators to understand. A z-score catches sudden unusual "
             "changes even before a limit is crossed. Together they catch both known and unknown problems.",
             "The CNC bearing fault was caught by the limit (vibration 2.93 &gt; 2.8 mm/s); the compressor leak was caught first by "
             "the z-score (3.7)."),
            ("What is the alert cooldown? Is it the same as debouncing?",
             "<strong>Cooldown:</strong> after an alert, the same machine cannot send another alert for 2.5 s, so one fault does not "
             "produce dozens of repeated alerts. <strong>Debouncing</strong> is different: it waits until a signal stays abnormal "
             "for some time before giving the first alert.",
             "Without cooldown, CNC-01 would alert at every sample above 2.8 mm/s; with cooldown there were only 7 alerts in total."),
            ("What is OEE and how did you calculate it?",
             "OEE = <strong>Availability × Performance × Quality</strong>. Availability = share of samples where the machine was "
             "RUNNING. Performance = actual parts compared with ideal parts. Quality = good parts ÷ total parts.",
             "CNC-01: 0.333 × 0.478 × 0.972 = <strong>0.155</strong> (15.5 %)."),
            ("Why is the line OEE only 0.330?",
             "All three machines were deliberately given faults and stayed DEGRADED for a large part of the run, so availability and "
             "performance fell. The line value is the average of the three machines. It shows that OEE reacts to faults; it is not a "
             "real factory benchmark.",
             "(0.155 + 0.312 + 0.522) ÷ 3 = <strong>0.330</strong>."),
            ("Why was the press fault detected late and the compressor fault early?",
             "Detection speed depends on the limit and on how fast the signal changes. The press limit (62 °C) is far above its normal "
             "48 °C, so the slow temperature rise took 15 samples to cross it. The compressor pressure dropped fast compared with "
             "its normal variation, so the z-score caught it in 2 samples. Lower limits catch faults earlier but give more false alarms.",
             "Delay after the fault started: CNC 7 samples, PRESS 15 samples, COMP 2 samples."),
            ("Why keep the alert engine separate from the dashboard?",
             "The dashboard is only for viewing and may be closed or slow. The alert engine must run all the time. Keeping them "
             "separate also lets alerts go to SMS, e-mail or a maintenance system without depending on the dashboard.",
             "At night, when nobody has the dashboard open, a PRESS-02 overheating alert still reaches the maintenance engineer by SMS."),
        ],
    ),
    # ------------------------------------------------------------------ 08
    dict(
        slug="p08-digital-maturity-rami-roi", num="08", label="Practical 08",
        title="Digital-Maturity Assessment, RAMI 4.0 Risk Mapping and Transformation ROI",
        short="Digital Maturity, RAMI 4.0 and ROI", kind="Strategy · Risk · ROI",
        blurb="Maturity score, RAMI risk map, roadmap, NPV/IRR/payback.",
        keywords="digital maturity assessment transformation rami 4.0 cybersecurity risk roadmap roi npv irr payback sensitivity sme priority",
        viva=[
            ("What is digital transformation and a digital-maturity assessment?",
             "<strong>Digital transformation</strong> means using digital technology (sensors, data, cloud, AI) to change how a "
             "company works and earns money. A <strong>digital-maturity assessment</strong> measures how digitally advanced a "
             "company is today, on a 1–5 scale, to decide what to improve first.",
             "Our simulated SME (120 employees, ₹42 crore turnover, Excel for quality, standalone CNCs) scored <strong>2.34 / 5 — "
             "Developing</strong>."),
            ("How was the maturity score calculated?",
             "There are 8 areas (dimensions) such as cybersecurity, smart factory, data, people and strategy. Each has 4–5 questions "
             "scored 1–5, and the dimension score is their average. Each dimension has a weight; the overall score = the sum of "
             "weight × score.",
             "Cybersecurity 1.60 × 0.15 + Smart factory 2.00 × 0.20 + Strategy 3.00 × 0.15 + … = <strong>2.34</strong>."),
            ("Why target maturity level 3 and not level 5?",
             "Level 3 (Defined) means processes are documented and repeatable, and it gives most of the benefit for a small company. "
             "Reaching level 5 costs much more than it returns. The money is better spent fixing the basic gaps first.",
             "Spending on AI optimisation (level 5) makes no sense while machines are not even connected and the network is not secure."),
            ("How is the priority score calculated?",
             "<strong>Priority = weight × gap</strong>, where gap = 3.0 (target) − current score. It shows which area to fix first, "
             "considering both how weak the area is and how important it is.",
             "Cybersecurity: 0.15 × (3.0 − 1.60) = <strong>0.210</strong>, the top priority. Sustainability has a big gap (0.75) but "
             "a low weight (0.05), so its priority is only 0.038."),
            ("What is RAMI 4.0?",
             "RAMI 4.0 (<strong>Reference Architectural Model Industrie 4.0</strong>) is a 3-D model from Germany's Industrie 4.0 "
             "platform for describing any Industry 4.0 system. Axis 1: <strong>6 layers</strong> — Asset, Integration, Communication, "
             "Information, Functional, Business. Axis 2: <strong>life cycle</strong> — type (design) and instance (the actual "
             "product). Axis 3: <strong>hierarchy</strong> — field device → control device → station → work centre → enterprise.",
             "Modbus-TCP data sent without any password is a <strong>Communication</strong>-layer problem at the <strong>station</strong> level."),
            ("How did you map and score the cyber risks?",
             "Each risk is placed on a RAMI layer and scored <strong>Risk = Likelihood (1–5) × Impact (1–5)</strong>: 20 or more = "
             "Critical, 12 or more = High, 6 or more = Medium, otherwise Low. The layer tells us what kind of fix is needed.",
             "Flat OT network with no DMZ → Integration layer, 5 × 5 = <strong>25, Critical</strong>. Legacy CNC controllers with "
             "an unsupported OS → Asset layer, 5 × 4 = <strong>20, Critical</strong>."),
            ("Explain the roadmap. Why is security in Phase 1?",
             "Three phases over 36 months: <strong>Phase 1</strong> (0–6 months) connect and secure; <strong>Phase 2</strong> "
             "(6–18 months) visualise and predict; <strong>Phase 3</strong> (18–36 months) optimise and scale. Security comes first "
             "because connecting machines to an insecure network creates new attack paths.",
             "Phase 1 (₹0.55 cr): asset register, OT/IT separation with a DMZ, connect 12 machines with sensors. Phase 2 (₹0.80 cr): "
             "OEE dashboard, predictive maintenance. Phase 3 (₹0.40 cr): AI scheduling, digital twin, ISO 27001."),
            ("What is NPV and why use a 12 % discount rate?",
             "NPV (<strong>Net Present Value</strong>) converts all future cash flows into today's value and adds them up. Future "
             "money is worth less than money today, so each year's amount is divided by (1 + r)<sup>year</sup>. NPV greater than 0 "
             "means the project creates value. We use 12 % because it reflects the project's risk; it is a common hurdle rate for "
             "Indian SMEs.",
             "Year 3's net cash of ₹1.63 crore is worth 1.63 ÷ 1.12³ ≈ ₹1.16 crore today. Total NPV = <strong>₹2.49 crore</strong>."),
            ("What are IRR and payback? What values did you get?",
             "<strong>IRR</strong> (Internal Rate of Return) is the discount rate at which NPV becomes zero; higher is better, and it "
             "is compared with the 12 % hurdle rate. <strong>Payback</strong> is how long it takes for the money earned to cover the "
             "money spent.",
             "IRR = <strong>63.5 %</strong>, far above 12 %. Cumulative cash is −0.56 at the end of year 2 and +1.07 at year 3, so "
             "payback = 2 + 0.56 ÷ 1.63 = <strong>2.34 years</strong>."),
            ("What is sensitivity analysis? What could make the ROI case fail?",
             "Sensitivity analysis checks how the result changes if our assumptions are wrong. We changed the benefits by ±20 % and "
             "recalculated NPV; it stayed positive, so the plan is robust. The case could still fail if the starting OEE is lower than "
             "assumed, machine connection is delayed, a cyber attack happens during rollout, or a customer cuts prices.",
             "NPV = ₹1.57 crore at −20 % benefit, ₹2.49 crore as planned, and ₹3.42 crore at +20 % benefit."),
        ],
    ),
]


# ---------------------------------------------------------------------------
# Question bank: the manual's own "9. Viva-Voce / Further Work" questions for
# each practical, answered in the same easy style. (question, answer, example)
# ---------------------------------------------------------------------------
BANK = {
    "p01-iiot-mqtt-sensor-network": [
        ("Why is MQTT preferred over HTTP for shop-floor telemetry?",
         "HTTP is request/response: every reading needs a new request (or a keep-alive request), and the server must be "
         "addressed directly. MQTT keeps <strong>one TCP connection</strong> open, has only a <strong>2-byte fixed header</strong>, "
         "and the broker separates the sender from the receivers. For thousands of small, frequent readings MQTT uses less "
         "bandwidth, and QoS and Last Will help it survive a weak network.",
         "A sensor on a shaky Wi-Fi link: with MQTT QoS 1 a lost reading is resent and the Last Will tells everyone it went "
         "offline. With HTTP the request simply fails and nobody knows why."),
        ("What is the difference between QoS 0, 1 and 2?",
         "<strong>QoS 0</strong>: sent at most once and may be lost. <strong>QoS 1</strong>: sent at least once; the sender "
         "keeps resending until it gets a PUBACK, so a duplicate is possible. <strong>QoS 2</strong>: delivered exactly once "
         "using a 4-step handshake, but slower and needs more memory. Monitoring data usually uses QoS 1 and removes duplicates "
         "with a sequence number.",
         "Our sensor used QoS 1 and adds <code>seq</code> to every message. If the message with <code>seq=17</code> arrives "
         "twice, the dashboard simply ignores the second copy."),
        ("What does the retained flag do?",
         "The broker keeps the <strong>last retained message</strong> of a topic and sends it straight away to every new "
         "subscriber. This is good for status and settings. It is <strong>dangerous for measurements</strong>, because a new "
         "client would receive an old value as if it were current.",
         "If a 33 °C reading were retained, a dashboard opened an hour later would show 33 °C as “now”, even after the cabinet "
         "had cooled down. That is why only <code>{\"state\": \"online\"}</code> is retained."),
        ("How does the Last Will work?",
         "The client gives its will to the broker when it <strong>connects</strong>. If the broker sees the client disappear "
         "without saying goodbye (keep-alive timeout or the connection breaks), it publishes the will. If the client "
         "<strong>disconnects properly</strong>, the will is thrown away.",
         "Our will is <code>state = offline</code> on the retained status topic, with a 15 s keep-alive. Killing the sensor "
         "made the broker publish “offline”; stopping it normally did not."),
        ("Why use a wildcard subscription?",
         "One subscription can receive several related topics without writing each one in the code. <code>+</code> matches "
         "<strong>exactly one</strong> level, so it cannot accidentally pick up another zone or another line.",
         "<code>factory/line-1/zone-a/+</code> gets zone A's temperature, humidity and status, but <strong>not</strong> "
         "<code>factory/line-1/zone-b/temperature</code>."),
        ("What further work can be done on this practical?",
         "Add <strong>TLS and username/password</strong> security, store the data in a time-series database such as "
         "<strong>InfluxDB</strong>, replace the fixed 32 °C limit with a rolling <strong>z-score or IsolationForest</strong> "
         "model, and after a reconnect remove duplicates using <code>(sensor_id, seq)</code>.",
         "With TLS on port 8883 nobody on the plant network can read or fake readings, and InfluxDB + Grafana can show a whole "
         "week of temperature history."),
    ],
    "p02-plc-ladder-logic": [
        ("What is the PLC scan cycle and why does it matter?",
         "The PLC copies all inputs into memory, solves the program from <strong>top to bottom</strong>, then writes all outputs, "
         "and repeats this at a fixed period. It matters because the program always sees one consistent snapshot of the inputs, "
         "and because the <strong>rung order and the scan time</strong> decide exactly when an output changes.",
         "Our scan is 50 ms. Because the jam rungs come before the motor rung, the jam latch and the motor stop happen in the "
         "<strong>same scan</strong> at 3.45 s."),
        ("Why is the motor contact placed in parallel with the Start button?",
         "It is the <strong>seal-in (holding) contact</strong>. Once the motor turns ON, its own contact keeps the rung true "
         "after the operator releases Start. Stop, E-stop or a latched fault, wired in series, break the path and drop the motor.",
         "Start was pressed at 0.5 s and released at 0.90 s, and the motor kept running until the jam stopped it at 3.45 s."),
        ("Why use a normally-closed contact for Stop and E-stop?",
         "This is <strong>fail-safe</strong> wiring. In a healthy circuit the contact is held closed. A broken wire, a loose "
         "terminal or a lost supply opens the circuit, and the machine stops. A normally-open Stop would fail dangerously: "
         "the button would silently stop working.",
         "If the Stop wire comes loose, an NC circuit stops the conveyor at once. With NO wiring the conveyor would keep running "
         "and pressing Stop would do nothing."),
        ("How does the TON timer work?",
         "TON = <strong>on-delay timer</strong>. It counts time while its rung is true. When the time reaches the preset, the "
         "<strong>done bit</strong> turns ON. If the rung becomes false earlier, the timer resets to zero and the done bit "
         "clears. It is an on-delay, <strong>not a latch</strong> (the latch is a separate SET coil).",
         "Preset 0.5 s: a carton blocking the jam sensor for a few hundred milliseconds is ignored, but the real jam from "
         "3.0 s made the timer finish at 3.45 s and latch the jam."),
        ("How do you guarantee only one traffic lamp is on?",
         "Each colour is a separate bit. The transition rung <strong>SETs the next colour and RESETs the current one</strong> "
         "on the same timer-done condition, in the same scan. The validation checks every scan row that the sum of the three "
         "lamp bits is never more than 1. A hardware interlock in the lamp wiring would give the same guarantee even if the "
         "software failed.",
         "At 6.5 s RED's timer finishes: GREEN is SET and RED is RESET in one scan, so no scan ever shows RED and GREEN together."),
        ("What further work can be done on this practical?",
         "Add a <strong>pedestrian request</strong> button that extends the red phase, add a <strong>flashing amber</strong> "
         "mode (for example at night), and <strong>port the rungs to OpenPLC or a Siemens S7-1200</strong> using the same tag "
         "names.",
         "Pedestrian presses the button during GREEN → after AMBER the RED phase lasts longer so people can cross safely."),
    ],
    "p03-predictive-maintenance-cmapss": [
        ("What is remaining useful life and why is it a regression problem?",
         "RUL is the <strong>number of cycles left before failure</strong>. It is a continuous number that decreases over time, "
         "so we predict it with <strong>regression</strong>. Classification would only give a rough band (like “healthy / "
         "failing”) and would lose the distance to failure, which is exactly what maintenance planning needs.",
         "Classification: “will fail soon: yes”. Regression: “69 cycles left”, which lets the planner pick the exact shift "
         "for maintenance."),
        ("Why cap RUL at 125 cycles?",
         "Above about 125 cycles the engine is healthy and the sensor differences are mostly noise. Capping stops the training "
         "from being dominated by these long healthy periods and makes the model learn the <strong>wear-out stage</strong>, "
         "where decisions are actually made.",
         "An engine with 180 cycles left and one with 140 left look the same on the sensors, so both are labelled 125."),
        ("Why split by engine rather than by row?",
         "Rows from one engine are very similar to each other. A row-wise split puts the same engine's data in both training "
         "and testing, so the model is tested on what it has already seen and the accuracy looks falsely high (<strong>data "
         "leakage</strong>). Grouping by engine keeps each engine completely on one side.",
         "If engine 7's cycle 150 is in training and cycle 151 is in testing, the model just copies the nearly identical answer. "
         "So we used 80 whole engines for training and 20 whole engines for validation."),
        ("Why is the NASA score asymmetric?",
         "Predicting the engine will last <strong>longer</strong> than it really does can cause an unplanned failure, which is "
         "dangerous. Predicting <strong>too early</strong> only costs an extra inspection. So late predictions get a bigger "
         "exponential penalty: with d = predicted − true, the score uses e<sup>d/10</sup> − 1 when late and "
         "e<sup>−d/13</sup> − 1 when early.",
         "20 cycles late: e<sup>2</sup> − 1 ≈ <strong>6.39</strong>. 20 cycles early: e<sup>1.54</sup> − 1 ≈ <strong>3.66</strong>. "
         "The same error costs almost twice as much when it is late."),
        ("What are the limits of this model?",
         "It is trained on <strong>one operating condition and one fault</strong> (FD001, HPC wear). It does not use the full "
         "shape of the sequence, gives <strong>no uncertainty</strong> estimate, and needs retraining for a different engine "
         "or operating regime. A real system would add drift monitoring and a safety margin.",
         "On FD002 (six operating conditions) the model would have to be retrained. A safety margin means acting when the "
         "predicted RUL drops below, say, 30 cycles, not 0."),
        ("What further work can be done on this practical?",
         "Use an <strong>LSTM or temporal CNN</strong> over the full sensor history, use <strong>quantile regression</strong> to "
         "give a prediction range, and add a <strong>cost model</strong> that turns RUL error into maintenance cost.",
         "Quantile regression could say “RUL 60–95 cycles, most likely 80”, and the planner schedules for the safe value of 60."),
    ],
    "p04-digital-twin-cnc-spindle": [
        ("What is the difference between a digital shadow and a digital twin?",
         "A <strong>digital shadow</strong> receives data from the machine but sends nothing back. A <strong>digital twin</strong> "
         "closes the loop: its estimate or prediction affects a <strong>decision, a set-point or a maintenance action</strong>. "
         "The difference is the <strong>direction of the arrow</strong>, not how complex the model is.",
         "A screen that only shows live spindle temperature is a shadow. Our twin, which says “STOP — replace the bearing”, "
         "is a twin (it would be a full twin if it also cut the feed rate automatically)."),
        ("Why predict before reading the sensor?",
         "The prediction is what makes the <strong>residual</strong> meaningful. If the twin just copied the sensor, there is "
         "no independent value to compare, so a sensor fault or a model mismatch could never be detected. "
         "<strong>Predict-then-correct</strong> is the basis of every observer and Kalman filter.",
         "If the coolant pump fails, the real temperature rises above the twin's prediction, and the residual grows to "
         "“CHECK”. If the twin copied the sensor, the residual would stay 0 and the fault would be invisible."),
        ("How is bearing wear estimated without a wear sensor?",
         "Vibration depends on wear and load: <code>v = 1.15 + 3.1·wear + 0.16·load</code>. We <strong>invert</strong> this "
         "formula to get a noisy wear value from the measured vibration, then <strong>filter</strong> it. The accuracy depends "
         "on how well the vibration model is calibrated and on there being no other source of vibration.",
         "Vibration 2.5 mm/s at load 0.5: wear = (2.5 − 1.15 − 0.08) ÷ 3.1 ≈ <strong>0.41</strong>. An unbalanced tool would "
         "also raise vibration and could be mistaken for wear, which is why calibration matters."),
        ("Why is the correction gain 0.35 and not 1.0?",
         "A gain of 1.0 makes the twin equal to the sensor, <strong>including its noise</strong>. 0.35 is a balance: fast "
         "enough to follow a real temperature change, smooth enough to ignore measurement noise. It is a trade-off between "
         "tracking and smoothing.",
         "Twin 40.0 °C, one noisy reading of 43.0 °C: the twin moves to 40 + 0.35 × 3 = <strong>41.05 °C</strong>, not 43 °C. "
         "If the heat is real, the next readings keep pulling it up."),
        ("What would a production twin add?",
         "Parameters <strong>learned from historical data</strong>, a <strong>Kalman filter</strong> with uncertainty, "
         "<strong>confidence bands on RUL</strong>, <strong>model-drift monitoring</strong>, and a real feedback channel that "
         "changes coolant flow or feed rate instead of only showing advice.",
         "When health drops below 55 %, the twin automatically reduces the feed rate and raises coolant flow."),
        ("What further work can be done on this practical?",
         "Extend the twin to a <strong>three-axis</strong> model, identify the thermal parameters with <strong>recursive least "
         "squares</strong>, and connect the advice to a <strong>CMMS work order</strong>.",
         "Recursive least squares learns the heat-capacity (55) and cooling (0.22) values from real temperature logs instead of "
         "guessing them, and a STOP advice opens a work order for the maintenance team."),
    ],
    "p05-edge-computing-digital-twin": [
        ("Why run inference at the edge instead of the cloud?",
         "Because the decision has a <strong>deadline</strong>. A cloud round trip adds network delay and depends on the "
         "internet link, which a shop-floor loop cannot accept. The edge also <strong>keeps working when the plant loses "
         "internet</strong>, and it sends <strong>less data</strong> upstream.",
         "Edge decision 39.79 ms vs a 142 ms cloud round trip (~3.6× faster), and 78.1 % less data sent."),
        ("What is the trade-off of edge deployment?",
         "Edge devices have <strong>limited compute</strong>, <strong>model updates are harder</strong>, there are "
         "<strong>more devices to secure</strong>, and monitoring is spread out. The cloud is still better for training on data "
         "from the whole fleet and for long-term storage.",
         "A new RUL model must be tested and installed on all three station nodes; in the cloud it would be updated once."),
        ("Why use a rolling buffer instead of the whole history?",
         "The model expects a <strong>fixed-size feature vector</strong>, and the edge has limited memory. An 8-cycle window "
         "captures the recent trend and keeps each prediction <strong>O(1)</strong>, the same cost every cycle. A longer window "
         "would be smoother but would react more slowly.",
         "At cycle 20 or cycle 2,000 the node computes features from the same 8 values, so time and memory never grow."),
        ("How is the line RUL computed?",
         "It is the <strong>minimum RUL</strong> of all stations, because a serial line cannot produce more than its "
         "<strong>bottleneck</strong>. A more detailed model would include buffers and parallel stations, but the minimum is "
         "the right first approximation for a serial line.",
         "Press 28.5, Weld 24.1, Paint 25.7 → line RUL = <strong>24.1</strong>. With two parallel weld cells the line could "
         "still run at half speed, so the minimum would be too pessimistic."),
        ("What does OEE tell a plant manager that RUL does not?",
         "OEE (availability × performance × quality) tells how efficiently the line is producing <strong>right now</strong>. "
         "RUL is a <strong>forward-looking</strong> health estimate. A line can have acceptable OEE today and a short RUL; "
         "that is exactly our result at cycle 160.",
         "Cycle 160: OEE <strong>0.604</strong> (still producing) but line RUL only <strong>24.1</strong> (WATCH) → keep "
         "producing, but plan maintenance now."),
        ("What further work can be done on this practical?",
         "Use a real edge runtime (<strong>Docker + ONNX Runtime</strong>), add <strong>model-drift detection</strong>, take "
         "data through <strong>OPC-UA</strong>, and compare a gradient-boosted model <strong>quantised</strong> for the edge.",
         "Export the model to ONNX, run it in a Docker container on an industrial PC next to the weld station, and raise a "
         "drift alert when today's sensor values no longer look like the training data."),
    ],
    "p06-blockchain-traceability": [
        ("What is the difference between a hash chain and a blockchain?",
         "A <strong>hash chain</strong> links records by storing the previous record's hash. A <strong>blockchain</strong> adds "
         "a <strong>consensus rule</strong> (who may add blocks), a <strong>transaction validity rule</strong> (smart contract) "
         "and usually a <strong>Merkle tree</strong>. The chain is the data structure; consensus and the contract make it a "
         "ledger shared by many parties.",
         "A log file protected by hashes is a hash chain. Our ledger, where the ore supplier, steel mill, forge, logistics and "
         "retailer all follow the same rules, is a blockchain."),
        ("Why use a Merkle root instead of hashing the concatenated transactions?",
         "With a Merkle root you can prove one transaction is in a block using only <strong>log₂ n hashes</strong>, without "
         "downloading the whole block. It also shows <strong>which</strong> transaction changed, because the path to the root "
         "can be recomputed. One hash of everything joined together can only say “something changed”.",
         "A block with 8 transactions: the retailer proves the QC_PASS event is inside using only <strong>3 hashes</strong> "
         "(log₂ 8 = 3) instead of all 8 transactions."),
        ("What does proof of work actually prove?",
         "That some <strong>computing effort</strong> was spent to find a nonce that gives a hash below the target. It makes "
         "rewriting history expensive, because an attacker must redo the work for the changed block <strong>and every later "
         "block</strong>. It does <strong>not</strong> prove that the data is true.",
         "Block 1 needed 452 tries and block 2 needed 6,180. Changing block 1 means re-mining blocks 1, 2 and 3. But if a "
         "supplier signs a wrong weight, proof of work cannot catch it (garbage in, garbage out)."),
        ("Why is the product lifecycle a state machine?",
         "Because the <strong>order of events</strong> is part of what traceability means. A QC pass before assembly is invalid, "
         "no matter who signed it. Writing the allowed transitions into the contract stops this whole class of error when the "
         "data is written.",
         "Allowed path: EXTRACT → SMELT → FORGE → MACHINE → HEAT_TREAT → ASSEMBLE → QC_PASS → DISPATCH → RECEIVE. "
         "A RECEIVE before DISPATCH is rejected."),
        ("What would you change for a real deployment?",
         "Use <strong>ECDSA keys</strong> with a public-key registry, a <strong>permissioned consensus</strong> (Raft or PBFT), "
         "<strong>private channels</strong> for commercial data, <strong>off-chain storage</strong> for certificates and images, "
         "and <strong>ERP/MES integration</strong> so events are created automatically instead of typed.",
         "The QC certificate PDF is kept off-chain and only its hash goes on-chain; prices are shared only in a private "
         "channel between the factory and the retailer."),
        ("What further work can be done on this practical?",
         "Deploy the lifecycle contract on a local <strong>Ethereum testnet</strong> (Hardhat/Ganache) or as a "
         "<strong>Hyperledger Fabric chaincode</strong>, and measure transaction latency and throughput against the Python "
         "prototype.",
         "Write the 9-state lifecycle as a Solidity contract on Hardhat and compare how many transactions per second it handles "
         "with our Python version."),
    ],
    "p07-smart-manufacturing-monitoring": [
        ("Why separate the alert engine from the dashboard?",
         "The dashboard is only a <strong>display</strong> and may be closed or slow. The alert engine must <strong>run all the "
         "time</strong> and send notifications on its own. Keeping them separate also lets the same alerts go to a CMMS, "
         "e-mail or SMS without copying the detection logic.",
         "At night nobody has the dashboard open, but a PRESS-02 overheating alert still reaches the maintenance engineer by SMS."),
        ("Why use a rolling z-score instead of only fixed limits?",
         "A fixed limit encodes a known failure level but ignores the machine's <strong>normal variation</strong>. A rolling "
         "z-score adapts to the current operating band and catches a <strong>drift before it crosses the limit</strong>. "
         "Together they cover both known and unknown failures.",
         "CNC-01 was caught by the limit (vibration 2.93 &gt; 2.8 mm/s). COMP-03's air leak was caught by the z-score (3.7 "
         "&gt; 3.5) only 2 samples after it started, long before any limit."),
        ("What does the cooldown do and what does it risk?",
         "It allows <strong>at most one alert per machine every 2.5 s</strong>, so a long fault does not flood people with "
         "alerts. The risk: a <strong>second, different fault</strong> on the same machine within those 2.5 s is hidden. A "
         "real system would apply the cooldown per <strong>machine + reason</strong>.",
         "CNC-01 sends a vibration alert; 1 s later a temperature alert on CNC-01 is suppressed. Keying on (CNC-01, "
         "temperature) would let it through."),
        ("How is OEE calculated and what are its limits?",
         "<strong>OEE = availability × performance × quality.</strong> Its value depends on how availability and performance "
         "are defined, and a single number can <strong>hide the cause</strong> of the loss. So it should always be shown split "
         "into its three factors, as we did.",
         "CNC-01: 0.333 × 0.478 × 0.972 = 0.155. The single 0.155 hides that the main loss is availability (0.333), not "
         "quality (0.972)."),
        ("What would you add before a real deployment?",
         "<strong>Authentication and TLS</strong> on MQTT, a <strong>time-series database</strong>, "
         "<strong>store-and-forward</strong> at the edge, alert <strong>acknowledgement and escalation</strong>, an "
         "<strong>asset hierarchy</strong>, a digital twin for each machine, and <strong>role-based access</strong> on the dashboard.",
         "If the internet is down for 10 minutes, store-and-forward keeps the readings at the edge and sends them later; an "
         "alert not acknowledged in 10 minutes is escalated to the shift manager."),
        ("What further work can be done on this practical?",
         "Replace the simulated publisher with <strong>OPC-UA tags from a real PLC</strong>, add an "
         "<strong>IsolationForest</strong> on multivariate windows, and close the loop by <strong>automatically creating a "
         "maintenance work order</strong> from an alert.",
         "IsolationForest looks at vibration, temperature and current together, so it can flag a combination that is unusual "
         "even when each value alone is normal."),
    ],
    "p08-digital-maturity-rami-roi": [
        ("Why not target maturity level 5?",
         "The last levels cost <strong>much more than they return</strong> for an SME. Level 3 (defined, repeatable, measured) "
         "captures most of the value. Aiming for 5 would take money away from the <strong>basic connectivity and security "
         "gaps</strong> that are blocking progress today.",
         "Our SME is at 2.34. Moving to 3.0 means connecting 12 machines and securing the network, which is far more useful now "
         "than AI-based self-optimisation (level 5)."),
        ("How is the priority score computed and why weight it?",
         "<strong>Priority = weight × gap</strong>. The weight shows how much that dimension matters to the business case; the "
         "gap shows how far it is from the target of 3.0. Multiplying them stops a low-importance area with a big gap from "
         "outranking an important area with a moderate gap.",
         "Cybersecurity: 0.15 × 1.40 = <strong>0.210</strong> (top). Sustainability: 0.05 × 0.75 = <strong>0.038</strong>, so it "
         "ranks low despite its gap."),
        ("What is RAMI 4.0 and why use it for risk mapping?",
         "RAMI 4.0 is a <strong>3-D reference architecture</strong> for Industrie 4.0: <strong>layers</strong> (asset → "
         "business), <strong>life-cycle phases</strong> (type → instance) and <strong>hierarchy levels</strong> (field device → "
         "enterprise). It gives everyone a <strong>common language</strong> for where a risk sits, and the position points to "
         "the fix.",
         "“No DMZ” is an <strong>Integration-layer</strong> problem with <strong>enterprise-level</strong> impact, which "
         "immediately suggests the fix: split the network into zones and conduits."),
        ("Why discount at 12 % and not at the cost of debt?",
         "The discount rate should reflect the <strong>risk of the project</strong>, not only the cost of borrowing. A "
         "transformation project has adoption, technology and execution risk, so a rate above the risk-free rate is right. "
         "<strong>12 %</strong> is a common hurdle rate for an Indian manufacturing SME.",
         "Even if a bank loan cost less, we still use 12 %: year-3 cash of ₹1.63 cr is worth 1.63 ÷ 1.12³ ≈ ₹1.16 cr today, "
         "giving NPV ₹2.49 cr."),
        ("What could make the ROI case fail?",
         "A <strong>lower OEE baseline</strong> than assumed, a <strong>delay in connecting machines</strong>, a <strong>cyber "
         "incident</strong> during rollout, or a <strong>customer price cut</strong> that removes the benefit. The sensitivity "
         "analysis covers the first; the phased roadmap and security-first order reduce the others.",
         "Even with benefits 20 % lower, NPV is still ₹1.57 cr (positive), so the case survives a moderate shortfall."),
        ("What further work can be done on this practical?",
         "Replace interview scores with an <strong>evidence-based audit</strong>, run a <strong>Monte Carlo simulation</strong> "
         "over benefit and adoption, and extend the roadmap with a <strong>skills plan</strong> and a <strong>vendor-selection "
         "matrix</strong>.",
         "Monte Carlo runs thousands of random “what-if” scenarios and reports something like “NPV is positive in most "
         "scenarios”, instead of just three cases (−20 %, plan, +20 %)."),
    ],
}

for _p in PRACTICALS:
    _p["bank"] = BANK[_p["slug"]]
