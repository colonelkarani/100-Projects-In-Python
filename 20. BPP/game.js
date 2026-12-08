// Game State Management
const GameState = {
    MENU: 'menu',
    PLAYING: 'playing',
    FEEDBACK: 'feedback',
    RESULTS: 'results',
    REVIEW: 'review'
};

// Spaced Repetition System
class SpacedRepetition {
    constructor() {
        this.storageKey = 'convulsions_spaced_repetition';
        this.load();
    }
    
    load() {
        const stored = localStorage.getItem(this.storageKey);
        if (stored) {
            this.data = JSON.parse(stored);
        } else {
            this.data = {};
        }
    }
    
    save() {
        localStorage.setItem(this.storageKey, JSON.stringify(this.data));
    }
    
    recordAttempt(caseId, stepIndex, isCorrect, concept) {
        if (!this.data[caseId]) {
            this.data[caseId] = { steps: {}, concepts: {} };
        }
        
        const stepKey = `step_${stepIndex}`;
        if (!this.data[caseId].steps[stepKey]) {
            this.data[caseId].steps[stepKey] = { attempts: [], lastReview: null };
        }
        
        this.data[caseId].steps[stepKey].attempts.push({
            isCorrect,
            timestamp: Date.now()
        });
        this.data[caseId].steps[stepKey].lastReview = Date.now();
        
        // Track by concept
        if (!this.data[caseId].concepts[concept]) {
            this.data[caseId].concepts[concept] = { correct: 0, total: 0 };
        }
        this.data[caseId].concepts[concept].total++;
        if (isCorrect) {
            this.data[caseId].concepts[concept].correct++;
        }
        
        this.save();
    }
    
    getDueCases() {
        const now = Date.now();
        const oneDay = 24 * 60 * 60 * 1000;
        const threeDays = 3 * oneDay;
        const sevenDays = 7 * oneDay;
        
        const due = [];
        for (const [caseId, data] of Object.entries(this.data)) {
            for (const [stepKey, stepData] of Object.entries(data.steps)) {
                const lastReview = stepData.lastReview || 0;
                const timeSinceReview = now - lastReview;
                const recentAttempts = stepData.attempts.filter(a => now - a.timestamp < sevenDays);
                const wrongAttempts = recentAttempts.filter(a => !a.isCorrect).length;
                
                let dueDate = null;
                if (wrongAttempts > 0) {
                    dueDate = lastReview + oneDay; // Review wrong answers after 1 day
                } else if (recentAttempts.length === 0) {
                    dueDate = lastReview + oneDay; // New or never reviewed
                } else {
                    dueDate = lastReview + threeDays; // Correct answers after 3 days
                }
                
                if (now >= dueDate) {
                    due.push({ caseId, stepKey, priority: wrongAttempts > 0 ? 'high' : 'normal' });
                }
            }
        }
        
        return due.sort((a, b) => a.priority === 'high' ? -1 : 1);
    }
    
    getConceptPerformance() {
        const concepts = {};
        for (const [caseId, data] of Object.entries(this.data)) {
            for (const [concept, perf] of Object.entries(data.concepts)) {
                if (!concepts[concept]) {
                    concepts[concept] = { correct: 0, total: 0 };
                }
                concepts[concept].correct += perf.correct;
                concepts[concept].total += perf.total;
            }
        }
        
        return Object.entries(concepts).map(([concept, perf]) => ({
            concept,
            accuracy: perf.total > 0 ? (perf.correct / perf.total * 100) : 0,
            ...perf
        })).sort((a, b) => a.accuracy - b.accuracy); // Weakest first
    }
}

// Algorithm Steps Definition
const AlgorithmSteps = {
    ABC: {
        name: "ABC Assessment",
        concept: "initial_stabilization",
        description: "Ensure Airway, Breathing, Circulation"
    },
    GLUCOSE: {
        name: "Check Glucose",
        concept: "investigations",
        description: "Check blood glucose (target: 4-6 mmol/L)"
    },
    FIRST_LINE: {
        name: "First-Line Anticonvulsant",
        concept: "first_line_drug",
        description: "Lorazepam 0.1 mg/kg IV (max 4 mg) or Midazolam 0.15 mg/kg IM"
    },
    REASSESS: {
        name: "Reassess",
        concept: "monitoring",
        description: "Wait 5 minutes, reassess seizure activity"
    },
    SECOND_LINE: {
        name: "Second-Line Anticonvulsant",
        concept: "second_line_drug",
        description: "Phenytoin 20 mg/kg IV or Phenobarbital 20 mg/kg IV"
    },
    INVESTIGATIONS: {
        name: "Investigations",
        concept: "investigations",
        description: "Consider CT/MRI, EEG, labs based on clinical context"
    }
};

// Patient Cases Database with Sequential Steps
function createPatientCases() {
    return [
        {
            id: "case_001",
            patient: {
                name: "Sarah M.",
                age: "18 months",
                gender: "Female",
                chiefComplaint: "Active convulsions for 5 minutes",
                history: "Previously healthy child. No history of seizures. Mother reports fever started this morning.",
                vitalSigns: {
                    "Temperature": "38.5°C",
                    "Heart Rate": "140 bpm",
                    "Respiratory Rate": "32/min",
                    "Blood Pressure": "90/60 mmHg",
                    "O2 Saturation": "94%",
                    "Blood Glucose": "Pending"
                },
                skinTone: [255, 220, 177],
                imageColor: [255, 200, 200],
                seizureStartTime: 5 // minutes
            },
            steps: [
                {
                    stepType: "ABC",
                    question: "Step 1: What is your FIRST priority?",
            options: [
                {
                    text: "Ensure airway, breathing, and circulation (ABC)",
                    isCorrect: true,
                            feedback: "✓ Correct! ABC is always first. Airway must be secured before any other intervention.",
                            wrongReason: null
                },
                {
                    text: "Order CT scan immediately",
                    isCorrect: false,
                            feedback: "✗ Incorrect. CT comes later, after stabilization.",
                            wrongReason: "Unstable patients cannot be safely transported. ABC first."
                },
                {
                    text: "Start IV fluids only",
                    isCorrect: false,
                            feedback: "✗ Incorrect. IV access is important but not first priority.",
                            wrongReason: "ABC assessment and seizure control take priority."
                },
                {
                    text: "Administer oral antipyretic",
                    isCorrect: false,
                            feedback: "✗ Incorrect. Oral meds are unsafe during active convulsions.",
                            wrongReason: "Aspiration risk. Cannot give oral medications during seizures."
                        }
                    ]
                },
                {
                    stepType: "GLUCOSE",
                    question: "Step 2: ABC is secured. What should you check next?",
                    options: [
                        {
                            text: "Check blood glucose",
                            isCorrect: true,
                            feedback: "✓ Correct! Always check glucose early. Target: 4-6 mmol/L.",
                            wrongReason: null
                        },
                        {
                            text: "Give first-line anticonvulsant immediately",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Check glucose first, then treat.",
                            wrongReason: "Hypoglycemia must be ruled out or corrected first."
                        },
                        {
                            text: "Order full blood count",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Glucose is more urgent.",
                            wrongReason: "Glucose check is immediate priority. Other labs can wait."
                        },
                        {
                            text: "Start antibiotics",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Glucose check comes first.",
                            wrongReason: "Glucose is time-critical. Infection workup can follow."
                        }
                    ]
                },
                {
                    stepType: "FIRST_LINE",
                    question: "Step 3: Glucose is 4.8 mmol/L (normal). Seizure continues at 7 minutes. Next step?",
                    options: [
                        {
                            text: "Lorazepam 0.1 mg/kg IV (first-line anticonvulsant)",
                            isCorrect: true,
                            feedback: "✓ Correct! Lorazepam 0.1 mg/kg IV is first-line. Max dose 4 mg.",
                            wrongReason: null
                        },
                        {
                            text: "Phenytoin 20 mg/kg IV",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Phenytoin is second-line, not first.",
                            wrongReason: "Phenytoin is second-line. Use benzodiazepines first."
                        },
                        {
                            text: "Wait 10 more minutes",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Status epilepticus (>5 min) needs immediate treatment.",
                            wrongReason: "Delaying increases risk of complications. Treat now."
                        },
                        {
                            text: "Paracetamol for fever",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Seizure control is priority, not fever.",
                            wrongReason: "Seizure control takes priority over fever management."
                        }
                    ]
                },
                {
                    stepType: "REASSESS",
                    question: "Step 4: Lorazepam given. What should you do now?",
                    options: [
                        {
                            text: "Wait 5 minutes and reassess seizure activity",
                            isCorrect: true,
                            feedback: "✓ Correct! Reassess after 5 minutes before escalating.",
                            wrongReason: null
                        },
                        {
                            text: "Give second-line drug immediately",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Wait and reassess first.",
                            wrongReason: "Need to assess response before escalating therapy."
                        },
                        {
                            text: "Discharge patient",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Patient needs monitoring.",
                            wrongReason: "Patient needs observation after anticonvulsant administration."
                        },
                        {
                            text: "Order MRI",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Reassess seizure first.",
                            wrongReason: "Imaging can wait. Seizure control is immediate priority."
                        }
                    ]
                },
                {
                    stepType: "INVESTIGATIONS",
                    question: "Step 5: Seizure stopped. Patient stable. What investigations are appropriate?",
                    options: [
                        {
                            text: "Consider CT if red flags, EEG if indicated, treat fever, parent education",
                            isCorrect: true,
                            feedback: "✓ Correct! Simple febrile convulsion: treat fever, consider imaging only if red flags.",
                            wrongReason: null
                        },
                        {
                            text: "Routine MRI and EEG for all",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Not all febrile convulsions need imaging.",
                            wrongReason: "Imaging only if red flags (focal features, persistent deficits)."
                        },
                        {
                            text: "Start long-term anticonvulsants",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Simple febrile convulsions don't need long-term meds.",
                            wrongReason: "Long-term anticonvulsants only if recurrent or complex."
                        },
                        {
                            text: "No investigations needed, discharge",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Need assessment and fever management.",
                            wrongReason: "Proper assessment and fever treatment required before discharge."
                        }
                    ]
                }
            ],
            correctSequence: [0, 0, 0, 0, 0]
        },
        {
            id: "case_002",
            patient: {
                name: "Michael K.",
                age: "3 years",
                gender: "Male",
                chiefComplaint: "Continuous convulsions for 20 minutes",
                history: "Known epilepsy on phenobarbital. Last dose taken 8 hours ago. No recent illness.",
                vitalSigns: {
                    "Temperature": "36.8°C",
                    "Heart Rate": "165 bpm",
                    "Respiratory Rate": "28/min",
                    "Blood Pressure": "100/65 mmHg",
                    "O2 Saturation": "92% on room air",
                    "Blood Glucose": "5.2 mmol/L"
                },
                skinTone: [230, 200, 170],
                imageColor: [200, 220, 255],
                seizureStartTime: 20 // minutes - STATUS EPILEPTICUS
            },
            steps: [
                {
                    stepType: "ABC",
                    question: "Step 1: ABC is secured. What is the critical time threshold?",
            options: [
                {
                            text: "Status epilepticus: >5 minutes. Immediate first-line treatment needed.",
                    isCorrect: true,
                            feedback: "✓ Correct! >5 minutes = status epilepticus. Needs immediate treatment.",
                            wrongReason: null
                },
                {
                            text: "Wait until 30 minutes before treating",
                    isCorrect: false,
                            feedback: "✗ Incorrect. Status epilepticus threshold is 5 minutes.",
                            wrongReason: ">5 minutes is status epilepticus. Delaying increases complications."
                },
                {
                            text: "Only treat if >60 minutes",
                    isCorrect: false,
                            feedback: "✗ Incorrect. Status epilepticus is >5 minutes.",
                            wrongReason: "Waiting 60 minutes would cause severe complications."
                },
                {
                            text: "No time threshold matters",
                    isCorrect: false,
                            feedback: "✗ Incorrect. Time matters critically.",
                            wrongReason: ">5 minutes = status epilepticus requiring immediate intervention."
                        }
                    ]
                },
                {
                    stepType: "FIRST_LINE",
                    question: "Step 2: Seizure duration: 20 minutes. Glucose normal (5.2 mmol/L). Next?",
                    options: [
                        {
                            text: "Lorazepam 0.1 mg/kg IV immediately (max 4 mg)",
                            isCorrect: true,
                            feedback: "✓ Correct! First-line: Lorazepam 0.1 mg/kg IV. Max cumulative dose 8 mg.",
                            wrongReason: null
                        },
                        {
                            text: "Phenytoin 20 mg/kg IV",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Phenytoin is second-line. Use benzodiazepines first.",
                            wrongReason: "Benzodiazepines (lorazepam/midazolam) are first-line."
                        },
                        {
                            text: "Wait and observe",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Status epilepticus needs immediate treatment.",
                            wrongReason: "20 minutes is well past the 5-minute threshold. Treat now."
                        },
                        {
                            text: "Oral diazepam",
                            isCorrect: false,
                            feedback: "✗ Incorrect. IV route is preferred for status epilepticus.",
                            wrongReason: "IV route is faster and more reliable. Oral has aspiration risk."
                        }
                    ]
                },
                {
                    stepType: "REASSESS",
                    question: "Step 3: Lorazepam given. Seizure continues at 25 minutes. What now?",
                    options: [
                        {
                            text: "Reassess after 5 minutes, then consider second-line if no response",
                            isCorrect: true,
                            feedback: "✓ Correct! Reassess response, then escalate if needed.",
                            wrongReason: null
                        },
                        {
                            text: "Give more lorazepam immediately",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Wait and reassess first.",
                            wrongReason: "Need to assess response before repeating dose."
                        },
                        {
                            text: "Discharge patient",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Patient needs escalation and monitoring.",
                            wrongReason: "Active seizures require hospital management."
                        },
                        {
                            text: "Only supportive care",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Need active anticonvulsant management.",
                            wrongReason: "Persistent seizures need escalation, not just support."
                        }
                    ]
                },
                {
                    stepType: "SECOND_LINE",
                    question: "Step 4: No response to lorazepam after 5 minutes. Seizure at 30 minutes. Next?",
                    options: [
                        {
                            text: "Second-line: Phenytoin 20 mg/kg IV or Phenobarbital 20 mg/kg IV",
                            isCorrect: true,
                            feedback: "✓ Correct! Second-line: Phenytoin or Phenobarbital 20 mg/kg IV.",
                            wrongReason: null
                        },
                        {
                            text: "More lorazepam only",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Max lorazepam reached. Need second-line.",
                            wrongReason: "Max cumulative lorazepam is 8 mg. Escalate to second-line."
                        },
                        {
                            text: "Wait longer",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Need escalation after failed first-line.",
                            wrongReason: "30 minutes of seizures needs immediate escalation."
                        },
                        {
                            text: "Discharge",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Patient needs ICU-level care.",
                            wrongReason: "Refractory status epilepticus requires ICU management."
                        }
                    ]
                },
                {
                    stepType: "INVESTIGATIONS",
                    question: "Step 5: Seizure controlled. Known epilepsy patient. What's appropriate?",
                    options: [
                        {
                            text: "Check phenobarbital levels, consider missed doses, adjust maintenance therapy",
                            isCorrect: true,
                            feedback: "✓ Correct! Check levels, assess compliance, adjust maintenance.",
                            wrongReason: null
                        },
                        {
                            text: "No investigations needed",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Need to investigate breakthrough seizure.",
                            wrongReason: "Breakthrough seizures need investigation (levels, compliance)."
                        },
                        {
                            text: "Routine CT/MRI for all",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Not needed if known epilepsy.",
                            wrongReason: "Imaging only if new focal features or red flags."
                        },
                        {
                            text: "Stop all anticonvulsants",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Patient needs maintenance therapy.",
                            wrongReason: "Known epilepsy requires continued maintenance therapy."
                        }
                    ]
                }
            ],
            correctSequence: [0, 0, 0, 0, 0]
        },
        {
            id: "case_003",
            patient: {
                name: "Emma L.",
                age: "2 years",
                gender: "Female",
                chiefComplaint: "Seizure during high fever, now resolved",
                history: "Seizure lasted 2 minutes and stopped spontaneously. Child is now postictal but arousable. Temperature 39.2°C.",
                vitalSigns: {
                    "Temperature": "39.2°C",
                    "Heart Rate": "130 bpm",
                    "Respiratory Rate": "26/min",
                    "Blood Pressure": "95/58 mmHg",
                    "O2 Saturation": "97%",
                    "Blood Glucose": "4.8 mmol/L",
                    "GCS": "13/15 (eyes open, verbal response appropriate, motor response to commands)"
                },
                skinTone: [255, 235, 205],
                imageColor: [255, 255, 200],
                seizureStartTime: 0 // Resolved
            },
            steps: [
                {
                    stepType: "ABC",
                    question: "Step 1: Seizure resolved (<5 min). ABC stable. What's the key time threshold?",
            options: [
                {
                            text: "<5 minutes = simple seizure. >5 minutes = status epilepticus requiring treatment.",
                    isCorrect: true,
                            feedback: "✓ Correct! <5 min = simple. >5 min = status epilepticus.",
                            wrongReason: null
                },
                {
                            text: "All seizures need immediate treatment",
                    isCorrect: false,
                            feedback: "✗ Incorrect. Only status epilepticus (>5 min) needs immediate treatment.",
                            wrongReason: "Simple seizures (<5 min) that resolve don't need immediate anticonvulsants."
                },
                {
                            text: "Time doesn't matter",
                    isCorrect: false,
                            feedback: "✗ Incorrect. 5 minutes is the critical threshold.",
                            wrongReason: "5 minutes separates simple seizures from status epilepticus."
                },
                {
                            text: "Only >30 minutes matters",
                    isCorrect: false,
                            feedback: "✗ Incorrect. Threshold is 5 minutes.",
                            wrongReason: "Status epilepticus is >5 minutes, not 30."
                        }
                    ]
                },
                {
                    stepType: "INVESTIGATIONS",
                    question: "Step 2: Simple febrile convulsion resolved. GCS 13/15. What investigations?",
                    options: [
                        {
                            text: "Neurological assessment, treat fever, investigate fever cause, parent education",
                            isCorrect: true,
                            feedback: "✓ Correct! Simple febrile convulsion: assess, treat fever, educate.",
                            wrongReason: null
                        },
                        {
                            text: "Routine MRI and EEG for all",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Not needed for simple febrile convulsions.",
                            wrongReason: "Imaging only if red flags (focal features, persistent deficits)."
                        },
                        {
                            text: "Start long-term anticonvulsants",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Simple febrile convulsions don't need long-term meds.",
                            wrongReason: "Long-term anticonvulsants only if recurrent or complex."
                        },
                        {
                            text: "Discharge without assessment",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Need proper assessment first.",
                            wrongReason: "Proper neurological assessment and fever management required."
                        }
                    ]
                }
            ],
            correctSequence: [0, 0]
        },
        {
            id: "case_004",
            patient: {
                name: "David R.",
                age: "5 years",
                gender: "Male",
                chiefComplaint: "Convulsions persisting despite first-line treatment",
                history: "Received lorazepam 0.1mg/kg IV 10 minutes ago. Seizure briefly stopped but restarted. No response to first-line anticonvulsant.",
                vitalSigns: {
                    "Temperature": "37.5°C",
                    "Heart Rate": "155 bpm",
                    "Respiratory Rate": "30/min",
                    "Blood Pressure": "105/70 mmHg",
                    "O2 Saturation": "95% on O2",
                    "Blood Glucose": "5.5 mmol/L"
                },
                skinTone: [240, 220, 190],
                imageColor: [220, 255, 220],
                seizureStartTime: 15 // minutes - persistent
            },
            steps: [
                {
                    stepType: "REASSESS",
                    question: "Step 1: Lorazepam given 10 min ago. Seizure restarted. Current duration: 15 minutes. What's the max cumulative lorazepam dose?",
            options: [
                {
                            text: "Max cumulative lorazepam: 8 mg total",
                    isCorrect: true,
                            feedback: "✓ Correct! Max cumulative lorazepam is 8 mg. If reached, escalate to second-line.",
                            wrongReason: null
                },
                {
                            text: "No maximum, keep giving lorazepam",
                    isCorrect: false,
                            feedback: "✗ Incorrect. Max cumulative dose is 8 mg.",
                            wrongReason: "Exceeding 8 mg increases respiratory depression risk. Escalate instead."
                },
                {
                            text: "Max is 4 mg",
                    isCorrect: false,
                            feedback: "✗ Incorrect. Max single dose is 4 mg, but cumulative is 8 mg.",
                            wrongReason: "Single dose max is 4 mg, but can repeat up to cumulative 8 mg total."
                },
                {
                            text: "Max is 20 mg",
                    isCorrect: false,
                            feedback: "✗ Incorrect. Max cumulative is 8 mg.",
                            wrongReason: "8 mg is the safe cumulative maximum. Higher doses risk complications."
                        }
                    ]
                },
                {
                    stepType: "SECOND_LINE",
                    question: "Step 2: Max lorazepam reached or no response. Seizure continues. Next?",
                    options: [
                        {
                            text: "Second-line: Phenytoin 20 mg/kg IV or Phenobarbital 20 mg/kg IV",
                            isCorrect: true,
                            feedback: "✓ Correct! Second-line: Phenytoin or Phenobarbital 20 mg/kg IV.",
                            wrongReason: null
                        },
                        {
                            text: "More lorazepam",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Max lorazepam reached. Need second-line.",
                            wrongReason: "Cannot exceed 8 mg cumulative lorazepam. Escalate to second-line."
                        },
                        {
                            text: "Wait longer",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Need immediate escalation.",
                            wrongReason: "Persistent seizures need immediate escalation, not waiting."
                        },
                        {
                            text: "Discharge",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Patient needs ICU-level care.",
                            wrongReason: "Refractory seizures require hospital management, not discharge."
                        }
                    ]
                },
                {
                    stepType: "INVESTIGATIONS",
                    question: "Step 3: Second-line given. What investigations are needed for refractory seizures?",
                    options: [
                        {
                            text: "Consider ICU transfer, continuous EEG, neuroimaging, metabolic workup",
                            isCorrect: true,
                            feedback: "✓ Correct! Refractory status epilepticus needs comprehensive workup and ICU care.",
                            wrongReason: null
                        },
                        {
                            text: "No investigations needed",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Refractory seizures need thorough investigation.",
                            wrongReason: "Need to identify cause of refractory seizures."
                        },
                        {
                            text: "Only basic labs",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Need comprehensive workup.",
                            wrongReason: "Refractory seizures need EEG, imaging, and metabolic workup."
                        },
                        {
                            text: "Discharge after second-line",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Patient needs ICU monitoring.",
                            wrongReason: "Refractory status epilepticus requires ICU-level care."
                        }
                    ]
                }
            ],
            correctSequence: [0, 0, 0]
        },
        {
            id: "case_005",
            patient: {
                name: "Olivia T.",
                age: "4 years",
                gender: "Female",
                chiefComplaint: "First-time seizure with right-sided weakness",
                history: "Previously healthy. Seizure started focally (right arm) then generalized. Now resolved. Right arm still weak.",
                vitalSigns: {
                    "Temperature": "37.0°C",
                    "Heart Rate": "120 bpm",
                    "Respiratory Rate": "24/min",
                    "Blood Pressure": "100/65 mmHg",
                    "O2 Saturation": "98%",
                    "Blood Glucose": "4.5 mmol/L"
                },
                skinTone: [250, 225, 195],
                imageColor: [255, 220, 255],
                seizureStartTime: 0 // Resolved
            },
            steps: [
                {
                    stepType: "ABC",
                    question: "Step 1: Seizure resolved. ABC stable. What's a red flag requiring urgent investigation?",
            options: [
                {
                            text: "Focal seizure + persistent focal neurological deficit = red flag",
                    isCorrect: true,
                            feedback: "✓ Correct! Focal seizures with persistent deficits need urgent investigation.",
                            wrongReason: null
                },
                {
                            text: "All first-time seizures are red flags",
                    isCorrect: false,
                            feedback: "✗ Incorrect. Only focal seizures with deficits are urgent red flags.",
                            wrongReason: "Simple generalized seizures without deficits may not need urgent imaging."
                },
                {
                            text: "No red flags if seizure resolved",
                    isCorrect: false,
                            feedback: "✗ Incorrect. Persistent deficits are red flags even if seizure stopped.",
                            wrongReason: "Persistent focal deficits indicate possible structural lesion."
                },
                {
                            text: "Only fever is a red flag",
                    isCorrect: false,
                            feedback: "✗ Incorrect. Focal deficits are more concerning.",
                            wrongReason: "Focal neurological deficits suggest structural pathology."
                        }
                    ]
                },
                {
                    stepType: "INVESTIGATIONS",
                    question: "Step 2: Focal seizure + persistent right arm weakness. What investigations?",
                    options: [
                        {
                            text: "Neuroimaging (CT/MRI), EEG, neurological assessment, admit for observation",
                            isCorrect: true,
                            feedback: "✓ Correct! Focal seizures with deficits need imaging, EEG, and admission.",
                            wrongReason: null
                        },
                        {
                            text: "Discharge with reassurance",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Focal deficits need investigation.",
                            wrongReason: "Risk of missing serious underlying cause (tumor, stroke, infection)."
                        },
                        {
                            text: "Start anticonvulsants only",
                            isCorrect: false,
                            feedback: "✗ Incorrect. Need to investigate cause first.",
                            wrongReason: "Must identify underlying cause before starting long-term treatment."
                        },
                        {
                            text: "Only antipyretics",
                            isCorrect: false,
                            feedback: "✗ Incorrect. This is not a febrile convulsion.",
                            wrongReason: "Focal seizures with deficits need neurological workup, not just fever treatment."
                        }
                    ]
                }
            ],
            correctSequence: [0, 0]
        }
    ];
}

// Game Class
class Game {
    constructor() {
        this.state = GameState.MENU;
        this.patientCases = createPatientCases();
        this.currentCaseIndex = 0;
        this.currentCase = null;
        this.currentStepIndex = 0;
        this.selectedOption = null;
        
        this.totalScore = 0;
        this.casesCompleted = 0;
        this.correctAnswers = 0;
        this.totalQuestions = 0;
        
        this.animationFrame = 0;
        this.animationId = null;
        
        // Seizure clock timer
        this.seizureTimer = null;
        this.seizureStartTime = null;
        this.seizureDuration = 0; // in seconds
        this.timerInterval = null;
        
        // Spaced repetition
        this.spacedRepetition = new SpacedRepetition();
        
        // Performance tracking by concept
        this.conceptPerformance = {};
        
        this.initializeElements();
        this.attachEventListeners();
        this.startAnimationLoop();
    }
    
    initializeElements() {
        // Screens
        this.menuScreen = document.getElementById('menuScreen');
        this.gameScreen = document.getElementById('gameScreen');
        this.resultsScreen = document.getElementById('resultsScreen');
        
        // Menu elements
        this.startButton = document.getElementById('startButton');
        this.reviewButton = document.getElementById('reviewButton');
        this.caseCount = document.getElementById('caseCount');
        
        // Game elements
        this.patientCanvas = document.getElementById('patientCanvas');
        this.ctx = this.patientCanvas.getContext('2d');
        this.patientStatus = document.getElementById('patientStatus');
        
        // Results elements
        this.menuButton = document.getElementById('menuButton');
        this.retryButton = document.getElementById('retryButton');
        
        // Update case count
        this.caseCount.textContent = `${this.patientCases.length} challenging cases available`;
    }
    
    attachEventListeners() {
        this.startButton.addEventListener('click', () => this.startGame());
        if (this.reviewButton) {
            this.reviewButton.addEventListener('click', () => this.showReviewMode());
        }
        this.menuButton.addEventListener('click', () => this.showMenu());
        this.retryButton.addEventListener('click', () => this.startGame());
        document.getElementById('continueButton').addEventListener('click', () => this.nextStep());
    }
    
    showReviewMode() {
        this.state = GameState.REVIEW;
        this.showScreen(GameState.REVIEW);
        this.renderReviewMode();
    }
    
    renderReviewMode() {
        // Create review mode content showing algorithm and drug tables
        const reviewContent = `
            <div class="review-container">
                <h2>Convulsions Management Algorithm Review</h2>
                
                <div class="review-section">
                    <h3>Algorithm Steps</h3>
                    <div class="algorithm-review">
                        <div class="review-step">
                            <strong>1. ABC Assessment</strong>
                            <p>Always first: Ensure Airway, Breathing, Circulation</p>
                        </div>
                        <div class="review-step">
                            <strong>2. Check Glucose</strong>
                            <p>Target: 4-6 mmol/L. Correct if low.</p>
                        </div>
                        <div class="review-step">
                            <strong>3. First-Line Anticonvulsant</strong>
                            <p>Lorazepam 0.1 mg/kg IV (max 4 mg single, 8 mg cumulative) OR Midazolam 0.15 mg/kg IM</p>
                        </div>
                        <div class="review-step">
                            <strong>4. Reassess</strong>
                            <p>Wait 5 minutes, reassess seizure activity</p>
                        </div>
                        <div class="review-step">
                            <strong>5. Second-Line (if no response)</strong>
                            <p>Phenytoin 20 mg/kg IV OR Phenobarbital 20 mg/kg IV</p>
                        </div>
                        <div class="review-step">
                            <strong>6. Investigations</strong>
                            <p>Consider CT/MRI, EEG, labs based on clinical context</p>
                        </div>
                    </div>
                </div>
                
                <div class="review-section">
                    <h3>Key Drug Doses</h3>
                    <table class="drug-table">
                        <tr>
                            <th>Drug</th>
                            <th>Route</th>
                            <th>Dose</th>
                            <th>Max Dose</th>
                        </tr>
                        <tr>
                            <td>Lorazepam</td>
                            <td>IV</td>
                            <td>0.1 mg/kg</td>
                            <td>4 mg single, 8 mg cumulative</td>
                        </tr>
                        <tr>
                            <td>Midazolam</td>
                            <td>IM</td>
                            <td>0.15 mg/kg</td>
                            <td>-</td>
                        </tr>
                        <tr>
                            <td>Phenytoin</td>
                            <td>IV</td>
                            <td>20 mg/kg</td>
                            <td>-</td>
                        </tr>
                        <tr>
                            <td>Phenobarbital</td>
                            <td>IV</td>
                            <td>20 mg/kg</td>
                            <td>-</td>
                        </tr>
                    </table>
                </div>
                
                <div class="review-section">
                    <h3>Time Thresholds</h3>
                    <ul class="threshold-list">
                        <li><strong>&lt;5 minutes:</strong> Simple seizure (if resolves)</li>
                        <li><strong>&gt;5 minutes:</strong> Status epilepticus (needs immediate treatment)</li>
                        <li><strong>&gt;10 minutes:</strong> Urgent escalation</li>
                        <li><strong>&gt;20 minutes:</strong> Critical - risk of complications</li>
                    </ul>
                </div>
                
                <div class="review-section">
                    <h3>Your Performance by Concept</h3>
                    <div id="conceptPerformanceDisplay"></div>
                </div>
                
                <button class="btn btn-primary" onclick="game.showMenu()">Back to Menu</button>
            </div>
        `;
        
        // Create review screen if it doesn't exist
        let reviewScreen = document.getElementById('reviewScreen');
        if (!reviewScreen) {
            reviewScreen = document.createElement('div');
            reviewScreen.id = 'reviewScreen';
            reviewScreen.className = 'screen';
            document.body.appendChild(reviewScreen);
        }
        reviewScreen.innerHTML = reviewContent;
        
        // Display concept performance
        const perfDisplay = document.getElementById('conceptPerformanceDisplay');
        if (perfDisplay) {
            const concepts = this.spacedRepetition.getConceptPerformance();
            if (concepts.length > 0) {
                let html = '<ul class="concept-performance-list">';
                concepts.forEach(concept => {
                    const color = concept.accuracy >= 80 ? 'green' : (concept.accuracy >= 60 ? 'orange' : 'red');
                    html += `<li class="concept-item ${color}">
                        <strong>${concept.concept.replace(/_/g, ' ')}:</strong> 
                        ${concept.accuracy.toFixed(1)}% (${concept.correct}/${concept.total})
                    </li>`;
                });
                html += '</ul>';
                perfDisplay.innerHTML = html;
            } else {
                perfDisplay.innerHTML = '<p>No performance data yet. Complete some cases to see your progress!</p>';
            }
        }
    }
    
    showScreen(screenName) {
        this.menuScreen.classList.remove('active');
        this.gameScreen.classList.remove('active');
        this.resultsScreen.classList.remove('active');
        const reviewScreen = document.getElementById('reviewScreen');
        if (reviewScreen) reviewScreen.classList.remove('active');
        
        switch(screenName) {
            case GameState.MENU:
                this.menuScreen.classList.add('active');
                break;
            case GameState.PLAYING:
            case GameState.FEEDBACK:
                this.gameScreen.classList.add('active');
                break;
            case GameState.RESULTS:
                this.resultsScreen.classList.add('active');
                break;
            case GameState.REVIEW:
                if (reviewScreen) reviewScreen.classList.add('active');
                break;
        }
    }
    
    startGame() {
        this.state = GameState.PLAYING;
        this.currentCaseIndex = 0;
        this.totalScore = 0;
        this.casesCompleted = 0;
        this.correctAnswers = 0;
        this.totalQuestions = 0;
        this.loadCase(this.currentCaseIndex);
        this.showScreen(GameState.PLAYING);
    }
    
    loadCase(index) {
        if (index >= 0 && index < this.patientCases.length) {
            this.currentCase = this.patientCases[index];
            this.currentStepIndex = 0;
            this.selectedOption = null;
            
            // Initialize seizure timer
            this.startSeizureTimer();
            
            this.updateGameDisplay();
            this.state = GameState.PLAYING;
            const feedbackPanel = document.getElementById('feedbackPanel');
            const algorithmPanel = document.getElementById('algorithmPanel');
            if (feedbackPanel) feedbackPanel.classList.add('hidden');
            if (algorithmPanel) algorithmPanel.classList.remove('hidden');
        }
    }
    
    startSeizureTimer() {
        if (this.timerInterval) {
            clearInterval(this.timerInterval);
        }
        
        const startMinutes = this.currentCase.patient.seizureStartTime || 0;
        this.seizureDuration = startMinutes * 60; // Convert to seconds
        this.seizureStartTime = Date.now() - (this.seizureDuration * 1000);
        
        this.timerInterval = setInterval(() => {
            this.seizureDuration = Math.floor((Date.now() - this.seizureStartTime) / 1000);
            this.updateSeizureClock();
        }, 1000);
        
        this.updateSeizureClock();
    }
    
    stopSeizureTimer() {
        if (this.timerInterval) {
            clearInterval(this.timerInterval);
            this.timerInterval = null;
        }
    }
    
    updateSeizureClock() {
        const clockEl = document.getElementById('seizureClock');
        if (!clockEl) return;
        
        const minutes = Math.floor(this.seizureDuration / 60);
        const seconds = this.seizureDuration % 60;
        const displayMinutes = minutes.toString().padStart(2, '0');
        const displaySeconds = seconds.toString().padStart(2, '0');
        
        clockEl.textContent = `${displayMinutes}:${displaySeconds}`;
        
        // Color coding based on time thresholds
        clockEl.className = 'seizure-clock';
        if (minutes >= 20) {
            clockEl.classList.add('critical');
        } else if (minutes >= 10) {
            clockEl.classList.add('warning');
        } else if (minutes >= 5) {
            clockEl.classList.add('status-epilepticus');
        }
    }
    
    getCurrentStep() {
        if (!this.currentCase || !this.currentCase.steps) return null;
        return this.currentCase.steps[this.currentStepIndex];
    }
    
    updateGameDisplay() {
        if (!this.currentCase) return;
        
        const patient = this.currentCase.patient;
        const currentStep = this.getCurrentStep();
        
        // Update patient info
        document.getElementById('patientName').textContent = patient.name;
        document.getElementById('patientAge').textContent = patient.age;
        document.getElementById('patientGender').textContent = patient.gender;
        document.getElementById('chiefComplaint').textContent = patient.chiefComplaint;
        document.getElementById('patientHistory').textContent = patient.history;
        
        // Update vital signs
        const vitalSignsContainer = document.getElementById('vitalSigns');
        vitalSignsContainer.innerHTML = '';
        for (const [key, value] of Object.entries(patient.vitalSigns)) {
            const vitalItem = document.createElement('div');
            vitalItem.className = 'vital-item';
            vitalItem.textContent = `${key}: ${value}`;
            vitalSignsContainer.appendChild(vitalItem);
        }
        
        // Update question and step progress
        if (currentStep) {
            document.getElementById('questionText').textContent = currentStep.question;
            const stepProgress = document.getElementById('stepProgress');
            if (stepProgress) {
                stepProgress.textContent = `Step ${this.currentStepIndex + 1} of ${this.currentCase.steps.length}`;
            }
        }
        
        // Update options
        this.renderOptions();
        
        // Update scores
        document.getElementById('totalScore').textContent = this.totalScore;
        document.getElementById('currentCaseNum').textContent = this.currentCaseIndex + 1;
        document.getElementById('totalCases').textContent = this.patientCases.length;
        document.getElementById('correctAnswers').textContent = this.correctAnswers;
        document.getElementById('totalQuestions').textContent = this.totalQuestions;
        
        // Update algorithm visualization
        this.updateAlgorithmDisplay();
        
        // Determine patient status
        const complaintLower = patient.chiefComplaint.toLowerCase();
        let status = 'normal';
        if (complaintLower.includes('active') || 
            (complaintLower.includes('convulsions') && !complaintLower.includes('resolved'))) {
            status = 'seizing';
        } else if (complaintLower.includes('resolved') || complaintLower.includes('postictal')) {
            status = 'resolved';
        }
        
        this.updatePatientVisualization(patient, status);
    }
    
    updateAlgorithmDisplay() {
        const algorithmPanel = document.getElementById('algorithmPanel');
        if (!algorithmPanel) return;
        
        const currentStep = this.getCurrentStep();
        if (!currentStep) return;
        
        const stepType = currentStep.stepType;
        const algorithmSteps = [
            { type: 'ABC', label: 'ABC', completed: this.currentStepIndex > 0 },
            { type: 'GLUCOSE', label: 'Glucose', completed: this.currentStepIndex > 1 },
            { type: 'FIRST_LINE', label: '1st-line', completed: this.currentStepIndex > 2 },
            { type: 'REASSESS', label: 'Reassess', completed: this.currentStepIndex > 3 },
            { type: 'SECOND_LINE', label: '2nd-line', completed: this.currentStepIndex > 4 },
            { type: 'INVESTIGATIONS', label: 'Investigations', completed: false }
        ];
        
        let html = '<div class="algorithm-flowchart">';
        algorithmSteps.forEach((step, idx) => {
            const isCurrent = step.type === stepType;
            const isCompleted = step.completed || (isCurrent && this.selectedOption !== null);
            const className = isCurrent ? 'current' : (isCompleted ? 'completed' : 'pending');
            
            html += `<div class="algorithm-step ${className}">`;
            html += `<div class="step-label">${step.label}</div>`;
            if (isCurrent && AlgorithmSteps[step.type]) {
                html += `<div class="step-detail">${AlgorithmSteps[step.type].description}</div>`;
            }
            html += `</div>`;
            
            if (idx < algorithmSteps.length - 1) {
                html += '<div class="algorithm-arrow">→</div>';
            }
        });
        html += '</div>';
        
        algorithmPanel.innerHTML = html;
    }
    
    renderOptions() {
        const container = document.getElementById('optionsContainer');
        container.innerHTML = '';
        
        const currentStep = this.getCurrentStep();
        if (!currentStep) return;
        
        currentStep.options.forEach((option, index) => {
            const button = document.createElement('div');
            button.className = 'option-button';
            if (this.selectedOption === index) {
                button.classList.add(option.isCorrect ? 'selected-correct' : 'selected-incorrect');
            }
            
            button.innerHTML = `
                <div class="option-number">${index + 1}</div>
                <div class="option-text">${option.text}</div>
            `;
            
            if (this.selectedOption === null) {
                button.addEventListener('click', () => this.selectOption(index));
            }
            
            container.appendChild(button);
        });
    }
    
    selectOption(index) {
        if (this.selectedOption !== null) return;
        
        this.selectedOption = index;
        const currentStep = this.getCurrentStep();
        if (!currentStep) return;
        
        const option = currentStep.options[index];
        this.totalQuestions++;
        
        const concept = AlgorithmSteps[currentStep.stepType]?.concept || 'unknown';
        
        if (option.isCorrect) {
            this.correctAnswers++;
            this.totalScore += 10;
        }
        
        // Track performance by concept
        if (!this.conceptPerformance[concept]) {
            this.conceptPerformance[concept] = { correct: 0, total: 0 };
        }
        this.conceptPerformance[concept].total++;
        if (option.isCorrect) {
            this.conceptPerformance[concept].correct++;
        }
        
        // Record in spaced repetition
        this.spacedRepetition.recordAttempt(
            this.currentCase.id,
            this.currentStepIndex,
            option.isCorrect,
            concept
        );
        
        this.state = GameState.FEEDBACK;
        this.showFeedback(option, currentStep);
        this.renderOptions(); // Re-render to show selection
        this.updateAlgorithmDisplay();
    }
    
    showFeedback(option, step) {
        const panel = document.getElementById('feedbackPanel');
        panel.classList.remove('hidden', 'correct', 'incorrect');
        panel.classList.add(option.isCorrect ? 'correct' : 'incorrect');
        
        document.getElementById('feedbackIcon').textContent = option.isCorrect ? '✓' : '✗';
        document.getElementById('feedbackTitle').textContent = option.isCorrect ? 'CORRECT' : 'INCORRECT';
        
        // Concise feedback (1-2 lines)
        let feedbackHTML = `<p>${option.feedback}</p>`;
        
        // Show wrong reasons for incorrect options
        if (!option.isCorrect && option.wrongReason) {
            feedbackHTML += `<p class="wrong-reason"><strong>Why wrong:</strong> ${option.wrongReason}</p>`;
        }
        
        // Show wrong reasons for other incorrect options (brief)
        if (!option.isCorrect && step.options) {
            const otherWrong = step.options.filter((opt, idx) => idx !== this.selectedOption && !opt.isCorrect);
            if (otherWrong.length > 0) {
                feedbackHTML += '<div class="other-wrong-reasons"><strong>Other options:</strong><ul>';
                otherWrong.forEach(opt => {
                    if (opt.wrongReason) {
                        feedbackHTML += `<li>${opt.wrongReason}</li>`;
                    }
                });
                feedbackHTML += '</ul></div>';
            }
        }
        
        document.getElementById('feedbackText').innerHTML = feedbackHTML;
        
        // Update continue button text
        const continueBtn = document.getElementById('continueButton');
        if (continueBtn) {
            const isLastStep = this.currentStepIndex >= this.currentCase.steps.length - 1;
            continueBtn.textContent = isLastStep ? 'Continue to Next Case →' : 'Continue to Next Step →';
        }
        
        // Update scores
        document.getElementById('totalScore').textContent = this.totalScore;
        document.getElementById('correctAnswers').textContent = this.correctAnswers;
    }
    
    nextStep() {
        // Move to next step in current case
        this.currentStepIndex++;
        this.selectedOption = null;
        
        if (this.currentStepIndex >= this.currentCase.steps.length) {
            // Case completed, move to next case
            this.nextCase();
        } else {
            // Continue with next step
            this.updateGameDisplay();
            this.state = GameState.PLAYING;
            document.getElementById('feedbackPanel').classList.add('hidden');
        }
    }
    
    nextCase() {
        this.stopSeizureTimer();
        this.currentCaseIndex++;
        this.casesCompleted++;
        
        if (this.currentCaseIndex >= this.patientCases.length) {
            this.showResults();
        } else {
            this.loadCase(this.currentCaseIndex);
        }
    }
    
    showResults() {
        this.stopSeizureTimer();
        this.state = GameState.RESULTS;
        this.showScreen(GameState.RESULTS);
        
        const totalPossible = this.patientCases.length * 10;
        const accuracy = this.totalQuestions > 0 ? 
            (this.correctAnswers / this.totalQuestions * 100) : 0;
        
        document.getElementById('finalScore').textContent = 
            `${this.totalScore} / ${totalPossible}`;
        document.getElementById('casesCompleted').textContent = 
            `${this.casesCompleted} / ${this.patientCases.length}`;
        document.getElementById('finalCorrect').textContent = 
            `${this.correctAnswers} / ${this.totalQuestions}`;
        document.getElementById('finalAccuracy').textContent = 
            `${accuracy.toFixed(1)}%`;
        
        // Performance message
        const messageEl = document.getElementById('performanceMessage');
        messageEl.className = 'performance-message';
        
        let message = '';
        if (accuracy >= 90) {
            message = 'Outstanding! Excellent clinical decision-making!';
            messageEl.classList.add('excellent');
        } else if (accuracy >= 75) {
            message = 'Good performance! Keep practicing!';
            messageEl.classList.add('good');
        } else if (accuracy >= 60) {
            message = 'Fair performance. Review the protocols.';
            messageEl.classList.add('fair');
        } else {
            message = 'Needs improvement. Review the cases and try again.';
            messageEl.classList.add('poor');
        }
        messageEl.textContent = message;
        
        // Show concept performance breakdown
        this.displayConceptPerformance();
    }
    
    displayConceptPerformance() {
        const concepts = this.spacedRepetition.getConceptPerformance();
        if (concepts.length === 0) return;
        
        // Try to add concept performance to results screen
        let perfSection = document.getElementById('conceptPerformanceResults');
        if (!perfSection) {
            perfSection = document.createElement('div');
            perfSection.id = 'conceptPerformanceResults';
            perfSection.className = 'concept-performance-section';
            const resultsContent = document.querySelector('.results-content');
            if (resultsContent) {
                resultsContent.appendChild(perfSection);
            }
        }
        
        let html = '<h3 style="margin-top: 20px; color: var(--dark-blue);">Performance by Concept:</h3><ul class="concept-performance-list">';
        concepts.forEach(concept => {
            const color = concept.accuracy >= 80 ? 'green' : (concept.accuracy >= 60 ? 'orange' : 'red');
            html += `<li class="concept-item ${color}">
                <strong>${concept.concept.replace(/_/g, ' ')}:</strong> 
                ${concept.accuracy.toFixed(1)}% (${concept.correct}/${concept.total})
            </li>`;
        });
        html += '</ul>';
        perfSection.innerHTML = html;
    }
    
    showMenu() {
        this.state = GameState.MENU;
        this.showScreen(GameState.MENU);
    }
    
    updatePatientVisualization(patient, status) {
        // Update status badge
        this.patientStatus.className = `status-badge status-${status}`;
        let statusText = 'Stable';
        if (status === 'seizing') {
            statusText = 'ACTIVE CONVULSIONS';
        } else if (status === 'resolved') {
            statusText = 'Postictal';
        }
        this.patientStatus.textContent = `Status: ${statusText}`;
        
        // Draw patient on canvas
        this.drawPatient(patient, status);
    }
    
    drawPatient(patient, status) {
        const ctx = this.ctx;
        const canvas = this.patientCanvas;
        const size = 200;
        const centerX = canvas.width / 2;
        const centerY = canvas.height / 2 - 20;
        
        // Clear canvas
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        
        const skin = `rgb(${patient.skinTone.join(',')})`;
        const frame = this.animationFrame;
        
        // Draw patient body
        // Head
        const headRadius = size * 0.22;
        const headY = centerY - size * 0.25;
        
        // Head glow for seizing
        if (status === 'seizing') {
            const glowRadius = headRadius + 10 + Math.sin(frame * 0.1) * 5;
            const gradient = ctx.createRadialGradient(centerX, headY, 0, centerX, headY, glowRadius);
            gradient.addColorStop(0, 'rgba(231, 76, 60, 0.3)');
            gradient.addColorStop(1, 'rgba(231, 76, 60, 0)');
            ctx.fillStyle = gradient;
            ctx.beginPath();
            ctx.arc(centerX, headY, glowRadius, 0, Math.PI * 2);
            ctx.fill();
        }
        
        // Hair
        ctx.fillStyle = 'rgb(80, 50, 30)';
        ctx.beginPath();
        for (let angle = 0; angle < Math.PI; angle += 0.1) {
            const x = centerX + Math.cos(angle) * headRadius * 0.9;
            const y = headY - Math.sin(angle) * headRadius * 0.9 - 5;
            if (angle === 0) {
                ctx.moveTo(x, y);
            } else {
                ctx.lineTo(x, y);
            }
        }
        ctx.fill();
        
        // Head
        ctx.fillStyle = skin;
        ctx.beginPath();
        ctx.arc(centerX, headY, headRadius, 0, Math.PI * 2);
        ctx.fill();
        
        // Body
        const bodyWidth = size * 0.3;
        const bodyHeight = size * 0.4;
        const bodyX = centerX - bodyWidth / 2;
        const bodyY = centerY + size * 0.15;
        
        ctx.fillStyle = skin;
        ctx.beginPath();
        ctx.ellipse(centerX, bodyY, bodyWidth / 2, bodyHeight / 2, 0, 0, Math.PI * 2);
        ctx.fill();
        
        // Clothing (shirt)
        ctx.fillStyle = '#aed6f1';
        ctx.beginPath();
        ctx.ellipse(centerX, bodyY, bodyWidth / 2, bodyHeight / 4, 0, 0, Math.PI * 2);
        ctx.fill();
        
        // Eyes
        const eyeY = headY - size * 0.05;
        const eyeSize = size * 0.04;
        const eyeOffset = size * 0.06;
        
        if (status === 'seizing') {
            // X eyes
            ctx.strokeStyle = '#e74c3c';
            ctx.lineWidth = 3;
            const offset = Math.sin(frame * 0.3) * 3;
            
            // Left eye
            ctx.beginPath();
            ctx.moveTo(centerX - eyeOffset - offset, eyeY - eyeSize);
            ctx.lineTo(centerX - eyeOffset / 2 - offset, eyeY + eyeSize);
            ctx.moveTo(centerX - eyeOffset / 2 - offset, eyeY - eyeSize);
            ctx.lineTo(centerX - eyeOffset - offset, eyeY + eyeSize);
            ctx.stroke();
            
            // Right eye
            ctx.beginPath();
            ctx.moveTo(centerX + eyeOffset / 2 + offset, eyeY - eyeSize);
            ctx.lineTo(centerX + eyeOffset + offset, eyeY + eyeSize);
            ctx.moveTo(centerX + eyeOffset + offset, eyeY - eyeSize);
            ctx.lineTo(centerX + eyeOffset / 2 + offset, eyeY + eyeSize);
            ctx.stroke();
            
            // Mouth (open)
            ctx.fillStyle = '#e74c3c';
            ctx.beginPath();
            ctx.ellipse(centerX, headY + size * 0.05, size * 0.03, size * 0.02, 0, 0, Math.PI * 2);
            ctx.fill();
        } else {
            // Normal eyes
            ctx.fillStyle = '#ffffff';
            ctx.beginPath();
            ctx.arc(centerX - eyeOffset, eyeY, eyeSize, 0, Math.PI * 2);
            ctx.fill();
            ctx.beginPath();
            ctx.arc(centerX + eyeOffset, eyeY, eyeSize, 0, Math.PI * 2);
            ctx.fill();
            
            ctx.fillStyle = '#000000';
            ctx.beginPath();
            ctx.arc(centerX - eyeOffset, eyeY, eyeSize * 0.6, 0, Math.PI * 2);
            ctx.fill();
            ctx.beginPath();
            ctx.arc(centerX + eyeOffset, eyeY, eyeSize * 0.6, 0, Math.PI * 2);
            ctx.fill();
            
            // Mouth
            ctx.strokeStyle = '#64646e';
            ctx.lineWidth = 2;
            ctx.beginPath();
            if (status === 'resolved') {
                ctx.arc(centerX, headY + size * 0.06, size * 0.04, 0, Math.PI);
            } else {
                ctx.arc(centerX, headY + size * 0.06, size * 0.04, Math.PI, 2 * Math.PI);
            }
            ctx.stroke();
        }
        
        // Arms
        ctx.strokeStyle = skin;
        ctx.lineWidth = size * 0.09;
        ctx.lineCap = 'round';
        
        const armStartY = bodyY - bodyHeight / 2 + size * 0.08;
        
        if (status === 'seizing') {
            // Jerky arm positions
            const armOffset = Math.sin(frame * 0.4) * 5;
            const leftArmX = bodyX - size * 0.18 + armOffset;
            const leftArmY = bodyY - bodyHeight / 2 - size * 0.05 + Math.cos(frame * 0.3) * 3;
            const rightArmX = bodyX + bodyWidth + size * 0.18 - armOffset;
            const rightArmY = bodyY - bodyHeight / 2 + size * 0.12 - Math.sin(frame * 0.3) * 3;
            
            ctx.beginPath();
            ctx.moveTo(bodyX, armStartY);
            ctx.lineTo(leftArmX, leftArmY);
            ctx.stroke();
            
            ctx.beginPath();
            ctx.moveTo(bodyX + bodyWidth, armStartY);
            ctx.lineTo(rightArmX, rightArmY);
            ctx.stroke();
        } else {
            // Normal arms
            ctx.beginPath();
            ctx.moveTo(bodyX, armStartY);
            ctx.lineTo(bodyX - size * 0.12, bodyY - bodyHeight / 2 + size * 0.22);
            ctx.stroke();
            
            ctx.beginPath();
            ctx.moveTo(bodyX + bodyWidth, armStartY);
            ctx.lineTo(bodyX + bodyWidth + size * 0.12, bodyY - bodyHeight / 2 + size * 0.22);
            ctx.stroke();
        }
        
        // Legs
        ctx.strokeStyle = '#3c3c50';
        ctx.lineWidth = size * 0.09;
        const legStartY = bodyY + bodyHeight / 2;
        const legOffsetX = size * 0.06;
        
        if (status === 'seizing') {
            const legOffset = Math.sin(frame * 0.35) * 4;
            ctx.beginPath();
            ctx.moveTo(bodyX + legOffsetX, legStartY);
            ctx.lineTo(bodyX + legOffsetX + legOffset, legStartY + size * 0.18);
            ctx.stroke();
            
            ctx.beginPath();
            ctx.moveTo(bodyX + bodyWidth - legOffsetX, legStartY);
            ctx.lineTo(bodyX + bodyWidth - legOffsetX - legOffset, legStartY + size * 0.18);
            ctx.stroke();
        } else {
            ctx.beginPath();
            ctx.moveTo(bodyX + legOffsetX, legStartY);
            ctx.lineTo(bodyX + legOffsetX, legStartY + size * 0.2);
            ctx.stroke();
            
            ctx.beginPath();
            ctx.moveTo(bodyX + bodyWidth - legOffsetX, legStartY);
            ctx.lineTo(bodyX + bodyWidth - legOffsetX, legStartY + size * 0.2);
            ctx.stroke();
        }
    }
    
    startAnimationLoop() {
        const animate = () => {
            if (this.state === GameState.PLAYING || this.state === GameState.FEEDBACK) {
                if (this.currentCase) {
                    const complaintLower = this.currentCase.patient.chiefComplaint.toLowerCase();
                    let status = 'normal';
                    if (complaintLower.includes('active') || 
                        (complaintLower.includes('convulsions') && !complaintLower.includes('resolved'))) {
                        status = 'seizing';
                    } else if (complaintLower.includes('resolved') || complaintLower.includes('postictal')) {
                        status = 'resolved';
                    }
                    this.drawPatient(this.currentCase.patient, status);
                }
            }
            this.animationFrame++;
            this.animationId = requestAnimationFrame(animate);
        };
        animate();
    }
}

// Initialize game when page loads
let game;
window.addEventListener('DOMContentLoaded', () => {
    game = new Game();
});

