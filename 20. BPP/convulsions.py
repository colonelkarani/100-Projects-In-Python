"""
Medical Simulation Game: Convulsions Management Trainer
A production-ready educational game for training medical professionals
on managing convulsions/seizures in pediatric patients.

Enhanced version with improved UI, better visualizations, and production-ready features.
"""

import pygame
import sys
import json
import random
import math
from enum import Enum
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
import os

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# Constants
WIDTH, HEIGHT = 1400, 800
FPS = 60

# Color Scheme (Modern Medical Theme)
class Colors:
    WHITE = (255, 255, 255)
    BLACK = (0, 0, 0)
    LIGHT_GRAY = (245, 245, 250)
    GRAY = (200, 200, 210)
    DARK_GRAY = (100, 100, 110)
    BLUE = (52, 152, 219)
    DARK_BLUE = (25, 75, 120)
    LIGHT_BLUE = (174, 214, 241)
    NAVY = (25, 42, 86)
    GREEN = (46, 204, 113)
    DARK_GREEN = (27, 120, 66)
    LIGHT_GREEN = (200, 255, 220)
    RED = (231, 76, 60)
    DARK_RED = (192, 57, 43)
    LIGHT_RED = (255, 220, 220)
    ORANGE = (230, 126, 34)
    YELLOW = (241, 196, 15)
    PURPLE = (155, 89, 182)
    BACKGROUND = (248, 249, 252)
    PANEL = (255, 255, 255)
    SHADOW = (0, 0, 0, 80)
    ACCENT = (74, 144, 226)

# Fonts with better fallbacks
class Fonts:
    def __init__(self):
        try:
            # Try to load custom fonts first
            self.title = pygame.font.Font(None, 56)
            self.large = pygame.font.Font(None, 40)
            self.medium = pygame.font.Font(None, 30)
            self.small = pygame.font.Font(None, 24)
            self.tiny = pygame.font.Font(None, 20)
        except:
            # Fallback to system fonts
            self.title = pygame.font.SysFont("segoe ui", 56, bold=True)
            self.large = pygame.font.SysFont("segoe ui", 40, bold=True)
            self.medium = pygame.font.SysFont("segoe ui", 30)
            self.small = pygame.font.SysFont("segoe ui", 24)
            self.tiny = pygame.font.SysFont("segoe ui", 20)

fonts = Fonts()

# Game States
class GameState(Enum):
    MENU = "menu"
    PLAYING = "playing"
    FEEDBACK = "feedback"
    RESULTS = "results"

# Patient Data Structure
@dataclass
class Patient:
    name: str
    age: str
    gender: str
    chief_complaint: str
    history: str
    vital_signs: Dict
    image_color: tuple  # RGB tuple for patient visualization
    skin_tone: tuple = (255, 220, 177)  # Default skin tone
    
class ManagementOption:
    def __init__(self, text: str, is_correct: bool, feedback: str, impact: str = ""):
        self.text = text
        self.is_correct = is_correct
        self.feedback = feedback
        self.impact = impact

class PatientCase:
    def __init__(self, patient: Patient, question: str, options: List[ManagementOption], 
                 correct_sequence: List[int], case_id: str = ""):
        self.patient = patient
        self.question = question
        self.options = options
        self.correct_sequence = correct_sequence
        self.case_id = case_id
        self.completed = False
        self.score = 0

# Patient Cases Database
def create_patient_cases():
    cases = []
    
    # Case 1: Acute Convulsion in 18-month-old
    patient1 = Patient(
        name="Sarah M.",
        age="18 months",
        gender="Female",
        chief_complaint="Active convulsions for 5 minutes",
        history="Previously healthy child. No history of seizures. Mother reports fever started this morning.",
        vital_signs={
            "Temperature": "38.5°C",
            "Heart Rate": "140 bpm",
            "Respiratory Rate": "32/min",
            "Blood Pressure": "90/60 mmHg",
            "O2 Saturation": "94%",
            "Blood Glucose": "Pending"
        },
        image_color=(255, 200, 200),
        skin_tone=(255, 220, 177)
    )
    
    case1_options = [
        ManagementOption(
            "Ensure airway, breathing, and circulation (ABC)",
            True,
            "✓ Correct! Always prioritize ABC in emergency situations. Airway and breathing must be secured before anything else.",
            "Patient's airway secured. Breathing stable. Ready for next intervention."
        ),
        ManagementOption(
            "Order CT scan immediately",
            False,
            "✗ Incorrect. While imaging may be needed, ABC must be established first. Unstable patients cannot be safely transported.",
            "Patient remains unstable. Time is critical."
        ),
        ManagementOption(
            "Start IV fluids only",
            False,
            "✗ Incorrect. IV access is important, but ABC assessment and seizure control take priority.",
            "Seizure continues. Patient needs immediate intervention."
        ),
        ManagementOption(
            "Administer oral antipyretic",
            False,
            "✗ Incorrect. Oral medications cannot be given during active convulsions due to aspiration risk.",
            "Patient unable to take oral medications. Seizure continues."
        )
    ]
    
    cases.append(PatientCase(
        patient1,
        "18-month-old Sarah presents with active convulsions lasting 5 minutes. What is your FIRST priority?",
        case1_options,
        [0],
        "case_001"
    ))
    
    # Case 2: Status Epilepticus
    patient2 = Patient(
        name="Michael K.",
        age="3 years",
        gender="Male",
        chief_complaint="Continuous convulsions for 20 minutes",
        history="Known epilepsy on phenobarbital. Last dose taken 8 hours ago. No recent illness.",
        vital_signs={
            "Temperature": "36.8°C",
            "Heart Rate": "165 bpm",
            "Respiratory Rate": "28/min",
            "Blood Pressure": "100/65 mmHg",
            "O2 Saturation": "92% on room air",
            "Blood Glucose": "5.2 mmol/L"
        },
        image_color=(200, 220, 255),
        skin_tone=(230, 200, 170)
    )
    
    case2_options = [
        ManagementOption(
            "Check blood glucose and give first-line anticonvulsant (e.g., lorazepam 0.1mg/kg IV)",
            True,
            "✓ Correct! After ABC is secured, check glucose and administer first-line anticonvulsant immediately for status epilepticus.",
            "Blood glucose normal. Anticonvulsant administered. Monitoring seizure activity."
        ),
        ManagementOption(
            "Wait and observe for 10 more minutes",
            False,
            "✗ Incorrect. Status epilepticus (>5 minutes) requires immediate treatment. Delaying increases risk of complications.",
            "Seizure continues. Risk of hypoxia and neurological damage increases."
        ),
        ManagementOption(
            "Discharge with instructions to follow-up in clinic",
            False,
            "✗ Incorrect. Active status epilepticus is a medical emergency requiring immediate treatment and monitoring.",
            "Patient remains in status epilepticus. Condition critical."
        ),
        ManagementOption(
            "Start broad-spectrum antibiotics only",
            False,
            "✗ Incorrect. While infection should be considered, seizure control is the immediate priority. No signs of infection here.",
            "Antibiotics started but seizure continues. Primary problem not addressed."
        )
    ]
    
    cases.append(PatientCase(
        patient2,
        "ABC is secured. Michael has been seizing for 20 minutes with normal glucose. Next action?",
        case2_options,
        [0],
        "case_002"
    ))
    
    # Case 3: Febrile Convulsion
    patient3 = Patient(
        name="Emma L.",
        age="2 years",
        gender="Female",
        chief_complaint="Seizure during high fever, now resolved",
        history="Seizure lasted 2 minutes and stopped spontaneously. Child is now postictal but arousable. Temperature 39.2°C.",
        vital_signs={
            "Temperature": "39.2°C",
            "Heart Rate": "130 bpm",
            "Respiratory Rate": "26/min",
            "Blood Pressure": "95/58 mmHg",
            "O2 Saturation": "97%",
            "Blood Glucose": "4.8 mmol/L",
            "GCS": "13/15 (eyes open, verbal response appropriate, motor response to commands)"
        },
        image_color=(255, 255, 200),
        skin_tone=(255, 235, 205)
    )
    
    case3_options = [
        ManagementOption(
            "Assess neurological status, treat fever, investigate cause of fever, and educate parents about febrile convulsions",
            True,
            "✓ Correct! Simple febrile convulsion resolved. Focus on fever management, assessment, and parent education.",
            "Fever treated. Full neurological assessment done. Parents counseled. Child stable."
        ),
        ManagementOption(
            "Start long-term anticonvulsant therapy immediately",
            False,
            "✗ Incorrect. Simple febrile convulsions typically do not require long-term anticonvulsant therapy unless recurrent or complex.",
            "Unnecessary medication started. Parents concerned about long-term implications."
        ),
        ManagementOption(
            "Discharge immediately without assessment",
            False,
            "✗ Incorrect. Even resolved seizures require proper neurological assessment and fever management before discharge.",
            "Child discharged without proper assessment. Risk of missed complications."
        ),
        ManagementOption(
            "Order MRI immediately",
            False,
            "✗ Incorrect. Neuroimaging is typically not indicated for simple febrile convulsions unless red flags present.",
            "Unnecessary imaging ordered. Cost and sedation risks without clear indication."
        )
    ]
    
    cases.append(PatientCase(
        patient3,
        "Emma's seizure has resolved. She is postictal but arousable with GCS 13/15. What is appropriate management?",
        case3_options,
        [0],
        "case_003"
    ))
    
    # Case 4: Persistent Convulsions
    patient4 = Patient(
        name="David R.",
        age="5 years",
        gender="Male",
        chief_complaint="Convulsions persisting despite first-line treatment",
        history="Received lorazepam 0.1mg/kg IV 10 minutes ago. Seizure briefly stopped but restarted. No response to first-line anticonvulsant.",
        vital_signs={
            "Temperature": "37.5°C",
            "Heart Rate": "155 bpm",
            "Respiratory Rate": "30/min",
            "Blood Pressure": "105/70 mmHg",
            "O2 Saturation": "95% on O2",
            "Blood Glucose": "5.5 mmol/L"
        },
        image_color=(220, 255, 220),
        skin_tone=(240, 220, 190)
    )
    
    case4_options = [
        ManagementOption(
            "Repeat first-line dose or escalate to second-line anticonvulsant (e.g., phenytoin or phenobarbital) per protocol",
            True,
            "✓ Correct! Persistent seizures after first-line treatment require escalation according to the convulsion management protocol.",
            "Second-line anticonvulsant administered. Continuous monitoring initiated. Preparing for possible ICU transfer."
        ),
        ManagementOption(
            "Continue to wait and observe",
            False,
            "✗ Incorrect. Persistent seizures require immediate escalation. Waiting increases risk of complications.",
            "Seizure continues. Patient condition deteriorating. Time-critical intervention delayed."
        ),
        ManagementOption(
            "Discharge patient",
            False,
            "✗ Incorrect. Active persistent seizures require hospital management. Discharge is unsafe.",
            "Attempted discharge of unstable patient. Safety risk identified."
        ),
        ManagementOption(
            "Only provide supportive care",
            False,
            "✗ Incorrect. While supportive care is important, persistent seizures require active anticonvulsant management.",
            "Supportive care provided but seizure continues. Specific treatment needed."
        )
    ]
    
    cases.append(PatientCase(
        patient4,
        "David received first-line anticonvulsant, but seizures persist. What is the next step?",
        case4_options,
        [0],
        "case_004"
    ))
    
    # Case 5: First-Time Seizure with Focal Features
    patient5 = Patient(
        name="Olivia T.",
        age="4 years",
        gender="Female",
        chief_complaint="First-time seizure with right-sided weakness",
        history="Previously healthy. Seizure started focally (right arm) then generalized. Now resolved. Right arm still weak.",
        vital_signs={
            "Temperature": "37.0°C",
            "Heart Rate": "120 bpm",
            "Respiratory Rate": "24/min",
            "Blood Pressure": "100/65 mmHg",
            "O2 Saturation": "98%",
            "Blood Glucose": "4.5 mmol/L"
        },
        image_color=(255, 220, 255),
        skin_tone=(250, 225, 195)
    )
    
    case5_options = [
        ManagementOption(
            "Complete neurological assessment, consider neuroimaging (CT/MRI), EEG, and admit for observation and workup",
            True,
            "✓ Correct! First-time focal seizure with focal neurological deficit requires thorough investigation including neuroimaging and EEG.",
            "Neuroimaging and EEG ordered. Patient admitted for observation. Neurology consulted."
        ),
        ManagementOption(
            "Discharge with reassurance only",
            False,
            "✗ Incorrect. Focal seizures with persistent deficits require investigation. Discharge without workup is inappropriate.",
            "Patient discharged without investigation. Risk of missing serious underlying cause."
        ),
        ManagementOption(
            "Start anticonvulsants and discharge",
            False,
            "✗ Incorrect. Need to investigate cause first. Not all first-time seizures require immediate long-term treatment.",
            "Treatment started without proper diagnosis. Underlying cause not addressed."
        ),
        ManagementOption(
            "Only give antipyretics",
            False,
            "✗ Incorrect. This is not a febrile convulsion. Focal seizures with deficits require neurological workup.",
            "Inappropriate treatment. Patient's condition not properly addressed."
        )
    ]
    
    cases.append(PatientCase(
        patient5,
        "Olivia presents with first-time focal seizure now resolved, but has persistent right arm weakness. Management?",
        case5_options,
        [0],
        "case_005"
    ))
    
    return cases

# Enhanced UI Components
class Button:
    def __init__(self, x, y, width, height, text, color=Colors.BLUE, hover_color=Colors.DARK_BLUE, 
                 text_color=Colors.WHITE, font=fonts.medium, border_radius=10, enabled=True, icon=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.font = font
        self.border_radius = border_radius
        self.enabled = enabled
        self.clicked = False
        self.hover_scale = 1.0
        self.icon = icon
        
    def draw(self, surface):
        mouse_pos = pygame.mouse.get_pos()
        is_hover = self.rect.collidepoint(mouse_pos) and self.enabled
        
        # Smooth hover animation
        if is_hover:
            self.hover_scale = min(1.05, self.hover_scale + 0.02)
        else:
            self.hover_scale = max(1.0, self.hover_scale - 0.02)
        
        color = self.hover_color if is_hover else self.color
        if not self.enabled:
            color = Colors.GRAY
            
        # Draw shadow
        shadow_rect = self.rect.copy()
        shadow_rect.x += 4
        shadow_rect.y += 4
        shadow_surface = pygame.Surface((shadow_rect.width, shadow_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surface, (0, 0, 0, 30), shadow_surface.get_rect(), 
                        border_radius=self.border_radius)
        surface.blit(shadow_surface, shadow_rect)
        
        # Draw button with scale effect
        draw_rect = self.rect.copy()
        if self.hover_scale != 1.0:
            draw_rect.width = int(self.rect.width * self.hover_scale)
            draw_rect.height = int(self.rect.height * self.hover_scale)
            draw_rect.center = self.rect.center
        
        pygame.draw.rect(surface, color, draw_rect, border_radius=self.border_radius)
        
        # Subtle gradient effect
        overlay = pygame.Surface((draw_rect.width, draw_rect.height), pygame.SRCALPHA)
        gradient_height = draw_rect.height // 2
        for i in range(gradient_height):
            alpha = int(30 * (1 - i / gradient_height))
            pygame.draw.line(overlay, (*Colors.WHITE[:3], alpha), 
                           (0, i), (draw_rect.width, i))
        surface.blit(overlay, draw_rect)
        
        # Border
        pygame.draw.rect(surface, Colors.WHITE, draw_rect, 2, border_radius=self.border_radius)
        
        # Text
        text_surf = self.font.render(self.text, True, self.text_color if self.enabled else Colors.DARK_GRAY)
        text_rect = text_surf.get_rect(center=draw_rect.center)
        surface.blit(text_surf, text_rect)
        
    def is_clicked(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos) and self.enabled:
                return True
        return False

class EnhancedPatientVisualization:
    @staticmethod
    def draw_patient(surface, x, y, size, patient: Patient, status="normal", frame=0):
        """Draw an enhanced patient representation with better graphics"""
        center_x, center_y = x + size // 2, y + size // 2
        skin = patient.skin_tone
        
        # Body outline
        body_rect = pygame.Rect(x + size * 0.35, y + size * 0.4, size * 0.3, size * 0.4)
        
        # Head
        head_radius = size * 0.22
        head_center = (center_x, y + size * 0.25)
        
        # Draw head with gradient effect
        for i in range(head_radius, 0, -2):
            shade_factor = 1 - (head_radius - i) / (head_radius * 2)
            shade = tuple(int(c * (0.9 + 0.1 * shade_factor)) for c in skin)
            pygame.draw.circle(surface, shade, head_center, int(i))
        
        # Hair
        hair_points = []
        for angle in range(0, 180, 15):
            rad = math.radians(angle)
            hair_x = head_center[0] + math.cos(rad) * head_radius * 0.9
            hair_y = head_center[1] - math.sin(rad) * head_radius * 0.9 - 5
            hair_points.append((hair_x, hair_y))
        if hair_points:
            pygame.draw.polygon(surface, (80, 50, 30), hair_points)
        
        # Body
        pygame.draw.ellipse(surface, skin, body_rect)
        # Body shading
        overlay = pygame.Surface((body_rect.width, body_rect.height), pygame.SRCALPHA)
        for i in range(body_rect.height):
            alpha = int(40 * (1 - i / body_rect.height))
            pygame.draw.line(overlay, (*Colors.BLACK[:3], alpha), 
                           (0, i), (body_rect.width, i))
        surface.blit(overlay, body_rect)
        
        # Clothing (simple top)
        shirt_rect = pygame.Rect(body_rect.x, body_rect.y, body_rect.width, body_rect.height * 0.5)
        pygame.draw.ellipse(surface, Colors.LIGHT_BLUE, shirt_rect)
        
        # Eyes
        eye_size = size * 0.04
        eye_y = head_center[1] - size * 0.05
        
        if status == "seizing":
            # X eyes with animation
            offset = int(3 * math.sin(frame * 0.3))
            # Left eye X
            pygame.draw.line(surface, Colors.RED, 
                           (center_x - size * 0.08 - offset, eye_y - eye_size), 
                           (center_x - size * 0.04 - offset, eye_y + eye_size), 3)
            pygame.draw.line(surface, Colors.RED, 
                           (center_x - size * 0.04 - offset, eye_y - eye_size), 
                           (center_x - size * 0.08 - offset, eye_y + eye_size), 3)
            # Right eye X
            pygame.draw.line(surface, Colors.RED, 
                           (center_x + size * 0.04 + offset, eye_y - eye_size), 
                           (center_x + size * 0.08 + offset, eye_y + eye_size), 3)
            pygame.draw.line(surface, Colors.RED, 
                           (center_x + size * 0.08 + offset, eye_y - eye_size), 
                           (center_x + size * 0.04 + offset, eye_y + eye_size), 3)
        else:
            # Normal eyes
            pygame.draw.circle(surface, Colors.WHITE, 
                             (center_x - size * 0.06, eye_y), int(eye_size))
            pygame.draw.circle(surface, Colors.WHITE, 
                             (center_x + size * 0.06, eye_y), int(eye_size))
            pygame.draw.circle(surface, Colors.BLACK, 
                             (center_x - size * 0.06, eye_y), int(eye_size * 0.6))
            pygame.draw.circle(surface, Colors.BLACK, 
                             (center_x + size * 0.06, eye_y), int(eye_size * 0.6))
        
        # Mouth
        if status == "seizing":
            # Open mouth (seizing)
            mouth_y = head_center[1] + size * 0.05
            pygame.draw.ellipse(surface, Colors.RED, 
                              (center_x - size * 0.03, mouth_y - size * 0.02, 
                               size * 0.06, size * 0.04))
        elif status == "resolved":
            # Slight frown (postictal)
            mouth_y = head_center[1] + size * 0.06
            pygame.draw.arc(surface, Colors.DARK_GRAY, 
                          (center_x - size * 0.04, mouth_y - size * 0.02, 
                           size * 0.08, size * 0.04), 0, math.pi, 2)
        else:
            # Normal smile
            mouth_y = head_center[1] + size * 0.06
            pygame.draw.arc(surface, Colors.DARK_GRAY, 
                          (center_x - size * 0.04, mouth_y - size * 0.02, 
                           size * 0.08, size * 0.04), math.pi, 2 * math.pi, 2)
        
        # Arms
        arm_width = size * 0.09
        arm_color = skin
        
        if status == "seizing":
            # Jerky arm positions with animation
            arm_offset = int(5 * math.sin(frame * 0.4))
            # Left arm
            arm_start = (body_rect.left, body_rect.top + size * 0.08)
            arm_end = (body_rect.left - size * 0.18 + arm_offset, 
                      body_rect.top - size * 0.05 + int(3 * math.cos(frame * 0.3)))
            pygame.draw.line(surface, arm_color, arm_start, arm_end, int(arm_width))
            # Right arm
            arm_start = (body_rect.right, body_rect.top + size * 0.08)
            arm_end = (body_rect.right + size * 0.18 - arm_offset, 
                      body_rect.top + size * 0.12 - int(3 * math.sin(frame * 0.3)))
            pygame.draw.line(surface, arm_color, arm_start, arm_end, int(arm_width))
        else:
            # Normal arm positions
            pygame.draw.line(surface, arm_color, 
                           (body_rect.left, body_rect.top + size * 0.1),
                           (body_rect.left - size * 0.12, body_rect.top + size * 0.22), int(arm_width))
            pygame.draw.line(surface, arm_color, 
                           (body_rect.right, body_rect.top + size * 0.1),
                           (body_rect.right + size * 0.12, body_rect.top + size * 0.22), int(arm_width))
        
        # Legs
        leg_width = size * 0.09
        leg_color = (60, 60, 80)  # Pants color
        if status == "seizing":
            # Legs in convulsing position
            leg_offset = int(4 * math.sin(frame * 0.35))
            pygame.draw.line(surface, leg_color, 
                           (body_rect.left + size * 0.06, body_rect.bottom),
                           (body_rect.left + size * 0.06 + leg_offset, 
                            body_rect.bottom + size * 0.18), int(leg_width))
            pygame.draw.line(surface, leg_color, 
                           (body_rect.right - size * 0.06, body_rect.bottom),
                           (body_rect.right - size * 0.06 - leg_offset, 
                            body_rect.bottom + size * 0.18), int(leg_width))
        else:
            # Normal leg positions
            pygame.draw.line(surface, leg_color, 
                           (body_rect.left + size * 0.06, body_rect.bottom),
                           (body_rect.left + size * 0.06, body_rect.bottom + size * 0.2), int(leg_width))
            pygame.draw.line(surface, leg_color, 
                           (body_rect.right - size * 0.06, body_rect.bottom),
                           (body_rect.right - size * 0.06, body_rect.bottom + size * 0.2), int(leg_width))
        
        # Status indicator glow
        if status == "seizing":
            # Red pulsing glow
            glow_radius = head_radius + 10 + int(5 * math.sin(frame * 0.5))
            glow_surface = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
            for i in range(glow_radius, 0, -2):
                alpha = int(50 * (1 - i / glow_radius))
                pygame.draw.circle(glow_surface, (*Colors.RED[:3], alpha), 
                                 (glow_radius, glow_radius), i)
            surface.blit(glow_surface, 
                        (head_center[0] - glow_radius, head_center[1] - glow_radius))

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Medical Simulation: Convulsions Management Trainer")
        self.clock = pygame.time.Clock()
        self.state = GameState.MENU
        
        self.patient_cases = create_patient_cases()
        self.current_case_index = 0
        self.current_case: Optional[PatientCase] = None
        self.selected_option: Optional[int] = None
        
        self.total_score = 0
        self.cases_completed = 0
        self.correct_answers = 0
        self.total_questions = 0
        
        self.feedback_timer = 0
        self.animation_frame = 0
        
        # Visual effects
        self.feedback_animation_alpha = 0
        self.feedback_animation_growing = True
        
    def draw_gradient_background(self, color1, color2, rect):
        """Draw a gradient background"""
        for i in range(rect.height):
            ratio = i / rect.height
            r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
            g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
            b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
            pygame.draw.line(self.screen, (r, g, b), 
                           (rect.x, rect.y + i), (rect.x + rect.width, rect.y + i))
        
    def draw_menu(self):
        # Gradient background
        self.draw_gradient_background(Colors.BACKGROUND, Colors.LIGHT_GRAY, 
                                     pygame.Rect(0, 0, WIDTH, HEIGHT))
        
        # Decorative elements
        for i in range(5):
            x = WIDTH // 6 * (i + 1)
            y = HEIGHT // 4 + int(30 * math.sin(self.animation_frame * 0.01 + i))
            pygame.draw.circle(self.screen, Colors.LIGHT_BLUE, (x, y), 80, 2)
        
        # Title with shadow
        title_text = "Medical Simulation"
        title_shadow = fonts.title.render(title_text, True, Colors.DARK_GRAY)
        title_surf = fonts.title.render(title_text, True, Colors.NAVY)
        title_rect = title_surf.get_rect(center=(WIDTH // 2 + 3, 153))
        self.screen.blit(title_shadow, title_rect)
        title_rect.center = (WIDTH // 2, 150)
        self.screen.blit(title_surf, title_rect)
        
        subtitle_text = "Convulsions Management Trainer"
        subtitle_surf = fonts.large.render(subtitle_text, True, Colors.BLUE)
        subtitle_rect = subtitle_surf.get_rect(center=(WIDTH // 2, 230))
        self.screen.blit(subtitle_surf, subtitle_rect)
        
        # Menu buttons
        start_button = Button(WIDTH // 2 - 180, 350, 360, 70, "Start Training", 
                            Colors.GREEN, Colors.DARK_GREEN, font=fonts.large)
        start_button.draw(self.screen)
        
        # Instructions panel
        inst_rect = pygame.Rect(WIDTH // 2 - 300, 480, 600, 220)
        pygame.draw.rect(self.screen, Colors.PANEL, inst_rect, border_radius=15)
        pygame.draw.rect(self.screen, Colors.BLUE, inst_rect, 3, border_radius=15)
        
        # Shadow for panel
        shadow_rect = inst_rect.copy()
        shadow_rect.x += 5
        shadow_rect.y += 5
        shadow_surf = pygame.Surface((shadow_rect.width, shadow_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surf, (0, 0, 0, 40), shadow_surf.get_rect(), border_radius=15)
        self.screen.blit(shadow_surf, shadow_rect)
        
        instructions = [
            "• Review patient cases and make management decisions",
            "• Select the most appropriate management option",
            "• Learn from detailed feedback to improve your skills",
            f"• {len(self.patient_cases)} challenging cases available"
        ]
        
        y_offset = inst_rect.y + 30
        for instruction in instructions:
            inst_surf = fonts.medium.render(instruction, True, Colors.DARK_GRAY)
            inst_rect_text = inst_surf.get_rect(centerx=inst_rect.centerx, y=y_offset)
            self.screen.blit(inst_surf, inst_rect_text)
            y_offset += 40
        
        # Footer
        footer_text = "Educational Medical Simulation Game | Production Ready"
        footer_surf = fonts.tiny.render(footer_text, True, Colors.GRAY)
        footer_rect = footer_surf.get_rect(center=(WIDTH // 2, HEIGHT - 30))
        self.screen.blit(footer_surf, footer_rect)
        
        return start_button
        
    def start_game(self):
        try:
            self.state = GameState.PLAYING
            self.current_case_index = 0
            self.total_score = 0
            self.cases_completed = 0
            self.correct_answers = 0
            self.total_questions = 0
            self.load_case(self.current_case_index)
            
            # Validate that case was loaded
            if not self.current_case:
                print("Error: Failed to load case. Returning to menu.")
                self.state = GameState.MENU
        except Exception as e:
            print(f"Error starting game: {e}")
            import traceback
            traceback.print_exc()
            self.state = GameState.MENU
        
    def load_case(self, index):
        if 0 <= index < len(self.patient_cases):
            self.current_case = self.patient_cases[index]
            self.selected_option = None
            self.feedback_timer = 0
            self.feedback_animation_alpha = 0
            
    def draw_patient_chart(self, patient: Patient):
        # Chart panel with shadow
        chart_rect = pygame.Rect(40, 100, 420, 620)
        
        # Shadow
        shadow_rect = chart_rect.copy()
        shadow_rect.x += 5
        shadow_rect.y += 5
        shadow_surf = pygame.Surface((shadow_rect.width, shadow_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surf, (0, 0, 0, 50), shadow_surf.get_rect(), border_radius=12)
        self.screen.blit(shadow_surf, shadow_rect)
        
        # Panel
        pygame.draw.rect(self.screen, Colors.PANEL, chart_rect, border_radius=12)
        pygame.draw.rect(self.screen, Colors.DARK_BLUE, chart_rect, 3, border_radius=12)
        
        # Title bar
        title_bar = pygame.Rect(chart_rect.x, chart_rect.y, chart_rect.width, 50)
        self.draw_gradient_background(Colors.DARK_BLUE, Colors.BLUE, title_bar)
        title_surf = fonts.large.render("Patient Chart", True, Colors.WHITE)
        self.screen.blit(title_surf, (chart_rect.x + 20, chart_rect.y + 12))
        
        y_pos = chart_rect.y + 70
        
        # Patient Info Section
        info_section = fonts.medium.render("Patient Information", True, Colors.DARK_BLUE)
        self.screen.blit(info_section, (chart_rect.x + 20, y_pos))
        y_pos += 35
        
        info_lines = [
            f"Name: {patient.name}",
            f"Age: {patient.age}",
            f"Gender: {patient.gender}",
        ]
        
        for line in info_lines:
            text_surf = fonts.small.render(line, True, Colors.BLACK)
            self.screen.blit(text_surf, (chart_rect.x + 30, y_pos))
            y_pos += 28
        
        y_pos += 15
        
        # Chief Complaint
        cc_label = fonts.medium.render("Chief Complaint:", True, Colors.DARK_BLUE)
        self.screen.blit(cc_label, (chart_rect.x + 20, y_pos))
        y_pos += 30
        
        # Wrap complaint text
        complaint_words = patient.chief_complaint.split()
        complaint_lines = []
        current_line = ""
        for word in complaint_words:
            test_line = current_line + word + " "
            if fonts.small.size(test_line)[0] < chart_rect.width - 50:
                current_line = test_line
            else:
                if current_line:
                    complaint_lines.append(current_line.strip())
                current_line = word + " "
        if current_line:
            complaint_lines.append(current_line.strip())
        
        for line in complaint_lines:
            text_surf = fonts.small.render(line, True, Colors.DARK_RED)
            self.screen.blit(text_surf, (chart_rect.x + 30, y_pos))
            y_pos += 24
        
        y_pos += 20
        
        # History
        hist_label = fonts.medium.render("History:", True, Colors.DARK_BLUE)
        self.screen.blit(hist_label, (chart_rect.x + 20, y_pos))
        y_pos += 30
        
        history_words = patient.history.split()
        history_lines = []
        current_line = ""
        for word in history_words:
            test_line = current_line + word + " "
            if fonts.tiny.size(test_line)[0] < chart_rect.width - 50:
                current_line = test_line
            else:
                if current_line:
                    history_lines.append(current_line.strip())
                current_line = word + " "
        if current_line:
            history_lines.append(current_line.strip())
        
        for line in history_lines:
            text_surf = fonts.tiny.render(line, True, Colors.DARK_GRAY)
            self.screen.blit(text_surf, (chart_rect.x + 30, y_pos))
            y_pos += 20
        
        y_pos += 25
        
        # Vital Signs Section
        vital_header = pygame.Rect(chart_rect.x + 15, y_pos, chart_rect.width - 30, 35)
        self.draw_gradient_background(Colors.LIGHT_BLUE, Colors.WHITE, vital_header)
        pygame.draw.rect(self.screen, Colors.BLUE, vital_header, 2, border_radius=5)
        
        vital_surf = fonts.medium.render("Vital Signs", True, Colors.DARK_BLUE)
        self.screen.blit(vital_surf, (chart_rect.x + 20, y_pos + 5))
        y_pos += 45
        
        for key, value in patient.vital_signs.items():
            vital_text = f"{key}: {value}"
            vital_surf = fonts.small.render(vital_text, True, Colors.BLACK)
            self.screen.blit(vital_surf, (chart_rect.x + 30, y_pos))
            y_pos += 26
        
    def draw_patient_image(self, patient: Patient, status="normal"):
        # Patient visualization area with enhanced design
        img_rect = pygame.Rect(500, 150, 280, 380)
        
        # Shadow
        shadow_rect = img_rect.copy()
        shadow_rect.x += 5
        shadow_rect.y += 5
        shadow_surf = pygame.Surface((shadow_rect.width, shadow_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surf, (0, 0, 0, 50), shadow_surf.get_rect(), border_radius=12)
        self.screen.blit(shadow_surf, shadow_rect)
        
        # Panel
        pygame.draw.rect(self.screen, Colors.PANEL, img_rect, border_radius=12)
        pygame.draw.rect(self.screen, Colors.DARK_GRAY, img_rect, 2, border_radius=12)
        
        # Background gradient
        bg_rect = pygame.Rect(img_rect.x + 5, img_rect.y + 5, img_rect.width - 10, img_rect.height - 60)
        self.draw_gradient_background(Colors.LIGHT_GRAY, Colors.WHITE, bg_rect)
        
        # Draw patient
        EnhancedPatientVisualization.draw_patient(
            self.screen, img_rect.x + 40, img_rect.y + 30, 
            200, patient, status, self.animation_frame
        )
        
        # Status label with background
        status_text = "Status: "
        if status == "seizing":
            status_text += "ACTIVE CONVULSIONS"
            status_color = Colors.RED
            bg_status = Colors.LIGHT_RED
        elif status == "resolved":
            status_text += "Postictal"
            status_color = Colors.ORANGE
            bg_status = (255, 235, 200)
        else:
            status_text += "Stable"
            status_color = Colors.GREEN
            bg_status = Colors.LIGHT_GREEN
        
        status_bg = pygame.Rect(img_rect.x + 10, img_rect.bottom - 45, img_rect.width - 20, 35)
        pygame.draw.rect(self.screen, bg_status, status_bg, border_radius=8)
        pygame.draw.rect(self.screen, status_color, status_bg, 2, border_radius=8)
        
        status_surf = fonts.small.render(status_text, True, status_color)
        status_rect = status_surf.get_rect(center=status_bg.center)
        self.screen.blit(status_surf, status_rect)
        
    def draw_question_and_options(self, case: PatientCase):
        # Question panel
        q_rect = pygame.Rect(820, 100, 540, 120)
        
        # Shadow
        shadow_rect = q_rect.copy()
        shadow_rect.x += 5
        shadow_rect.y += 5
        shadow_surf = pygame.Surface((shadow_rect.width, shadow_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surf, (0, 0, 0, 50), shadow_surf.get_rect(), border_radius=12)
        self.screen.blit(shadow_surf, shadow_rect)
        
        # Panel with gradient
        pygame.draw.rect(self.screen, Colors.PANEL, q_rect, border_radius=12)
        title_bar_q = pygame.Rect(q_rect.x, q_rect.y, q_rect.width, 35)
        self.draw_gradient_background(Colors.BLUE, Colors.LIGHT_BLUE, title_bar_q)
        pygame.draw.rect(self.screen, Colors.BLUE, q_rect, 3, border_radius=12)
        
        question_label = fonts.small.render("Clinical Question", True, Colors.WHITE)
        self.screen.blit(question_label, (q_rect.x + 15, q_rect.y + 8))
        
        # Wrap question text
        question_words = case.question.split()
        question_lines = []
        current_line = ""
        for word in question_words:
            test_line = current_line + word + " "
            if fonts.medium.size(test_line)[0] < q_rect.width - 40:
                current_line = test_line
            else:
                if current_line:
                    question_lines.append(current_line.strip())
                current_line = word + " "
        if current_line:
            question_lines.append(current_line.strip())
        
        y_pos = q_rect.y + 50
        for line in question_lines:
            q_surf = fonts.medium.render(line, True, Colors.BLACK)
            self.screen.blit(q_surf, (q_rect.x + 20, y_pos))
            y_pos += 32
        
        # Options
        option_start_y = 240
        option_height = 85
        option_gap = 12
        
        for i, option in enumerate(case.options):
            option_rect = pygame.Rect(820, option_start_y + i * (option_height + option_gap), 
                                    540, option_height)
            
            # Shadow
            shadow_opt = option_rect.copy()
            shadow_opt.x += 3
            shadow_opt.y += 3
            shadow_surf = pygame.Surface((shadow_opt.width, shadow_opt.height), pygame.SRCALPHA)
            pygame.draw.rect(shadow_surf, (0, 0, 0, 30), shadow_surf.get_rect(), border_radius=10)
            self.screen.blit(shadow_surf, shadow_opt)
            
            # Color based on selection and correctness
            if self.selected_option == i:
                if option.is_correct:
                    bg_color = Colors.LIGHT_GREEN
                    border_color = Colors.GREEN
                    border_width = 4
                else:
                    bg_color = Colors.LIGHT_RED
                    border_color = Colors.RED
                    border_width = 4
            else:
                bg_color = Colors.PANEL
                border_color = Colors.GRAY
                border_width = 2
            
            # Hover effect
            mouse_pos = pygame.mouse.get_pos()
            if option_rect.collidepoint(mouse_pos) and self.selected_option is None:
                bg_color = tuple(min(255, c + 15) for c in bg_color[:3])
                border_color = Colors.BLUE
            
            pygame.draw.rect(self.screen, bg_color, option_rect, border_radius=10)
            pygame.draw.rect(self.screen, border_color, option_rect, border_width, border_radius=10)
            
            # Option number
            num_bg = pygame.Rect(option_rect.x + 10, option_rect.y + 10, 30, 30)
            pygame.draw.rect(self.screen, Colors.BLUE, num_bg, border_radius=15)
            num_text = fonts.medium.render(str(i + 1), True, Colors.WHITE)
            num_rect = num_text.get_rect(center=num_bg.center)
            self.screen.blit(num_text, num_rect)
            
            # Wrap option text
            opt_words = option.text.split()
            opt_lines = []
            current_line = ""
            for word in opt_words:
                test_line = current_line + word + " "
                if fonts.small.size(test_line)[0] < option_rect.width - 60:
                    current_line = test_line
                else:
                    if current_line:
                        opt_lines.append(current_line.strip())
                    current_line = word + " "
            if current_line:
                opt_lines.append(current_line.strip())
            
            y_text = option_rect.y + 15
            for line in opt_lines:
                opt_surf = fonts.small.render(line, True, Colors.BLACK)
                self.screen.blit(opt_surf, (option_rect.x + 50, y_text))
                y_text += 22
            
            # Click detection
            if pygame.mouse.get_pressed()[0] and option_rect.collidepoint(pygame.mouse.get_pos()):
                if self.selected_option is None:
                    self.selected_option = i
                    self.state = GameState.FEEDBACK
                    self.feedback_timer = pygame.time.get_ticks()
                    self.total_questions += 1
                    if case.options[i].is_correct:
                        self.correct_answers += 1
                        self.total_score += 10
                    self.feedback_animation_alpha = 0
                    self.feedback_animation_growing = True
        
    def draw_feedback(self, case: PatientCase):
        if self.selected_option is not None:
            option = case.options[self.selected_option]
            
            # Feedback panel with animation
            fb_rect = pygame.Rect(820, 480, 540, 280)
            
            # Animation
            if self.feedback_animation_growing:
                self.feedback_animation_alpha += 8
                if self.feedback_animation_alpha >= 255:
                    self.feedback_animation_alpha = 255
                    self.feedback_animation_growing = False
            
            # Shadow
            shadow_fb = fb_rect.copy()
            shadow_fb.x += 5
            shadow_fb.y += 5
            shadow_surf = pygame.Surface((shadow_fb.width, shadow_fb.height), pygame.SRCALPHA)
            pygame.draw.rect(shadow_surf, (0, 0, 0, 50), shadow_surf.get_rect(), border_radius=12)
            self.screen.blit(shadow_surf, shadow_fb)
            
            if option.is_correct:
                fb_bg = Colors.LIGHT_GREEN
                fb_border = Colors.GREEN
                icon_text = "✓ CORRECT"
                icon_color = Colors.DARK_GREEN
            else:
                fb_bg = Colors.LIGHT_RED
                fb_border = Colors.RED
                icon_text = "✗ INCORRECT"
                icon_color = Colors.DARK_RED
            
            pygame.draw.rect(self.screen, fb_bg, fb_rect, border_radius=12)
            pygame.draw.rect(self.screen, fb_border, fb_rect, 4, border_radius=12)
            
            # Icon/Title with animation
            icon_size = 32 + int(5 * math.sin(self.animation_frame * 0.2))
            icon_surf = fonts.large.render(icon_text, True, icon_color)
            self.screen.blit(icon_surf, (fb_rect.x + 20, fb_rect.y + 15))
            
            # Feedback text
            feedback_lines = []
            current_line = ""
            for word in option.feedback.split():
                test_line = current_line + word + " "
                if fonts.small.size(test_line)[0] < fb_rect.width - 40:
                    current_line = test_line
                else:
                    if current_line:
                        feedback_lines.append(current_line.strip())
                    current_line = word + " "
            if current_line:
                feedback_lines.append(current_line.strip())
            
            y_pos = fb_rect.y + 60
            for line in feedback_lines:
                fb_surf = fonts.small.render(line, True, Colors.BLACK)
                self.screen.blit(fb_surf, (fb_rect.x + 20, y_pos))
                y_pos += 26
            
            # Impact text
            if option.impact:
                y_pos += 10
                impact_label = fonts.tiny.render("Impact:", True, Colors.DARK_GRAY)
                self.screen.blit(impact_label, (fb_rect.x + 20, y_pos))
                y_pos += 22
                
                impact_lines = []
                current_line = ""
                for word in option.impact.split():
                    test_line = current_line + word + " "
                    if fonts.tiny.size(test_line)[0] < fb_rect.width - 40:
                        current_line = test_line
                    else:
                        if current_line:
                            impact_lines.append(current_line.strip())
                        current_line = word + " "
                if current_line:
                    impact_lines.append(current_line.strip())
                
                for line in impact_lines:
                    impact_surf = fonts.tiny.render(line, True, Colors.DARK_GRAY)
                    self.screen.blit(impact_surf, (fb_rect.x + 30, y_pos))
                    y_pos += 20
            
            # Continue button
            continue_btn = Button(820, 780, 540, 60, "Continue to Next Case →", 
                                Colors.GREEN, Colors.DARK_GREEN, font=fonts.medium)
            continue_btn.draw(self.screen)
            
            return continue_btn
        
        return None
        
    def next_case(self):
        self.current_case_index += 1
        self.cases_completed += 1
        
        if self.current_case_index >= len(self.patient_cases):
            self.state = GameState.RESULTS
        else:
            self.load_case(self.current_case_index)
            self.state = GameState.PLAYING
        
    def draw_results(self):
        # Gradient background
        self.draw_gradient_background(Colors.BACKGROUND, Colors.LIGHT_GRAY, 
                                     pygame.Rect(0, 0, WIDTH, HEIGHT))
        
        # Results title
        title_surf = fonts.title.render("Training Complete!", True, Colors.NAVY)
        title_rect = title_surf.get_rect(center=(WIDTH // 2, 120))
        self.screen.blit(title_surf, title_rect)
        
        # Statistics panel
        stats_rect = pygame.Rect(WIDTH // 2 - 350, 200, 700, 450)
        
        # Shadow
        shadow_stats = stats_rect.copy()
        shadow_stats.x += 6
        shadow_stats.y += 6
        shadow_surf = pygame.Surface((shadow_stats.width, shadow_stats.height), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surf, (0, 0, 0, 50), shadow_surf.get_rect(), border_radius=15)
        self.screen.blit(shadow_surf, shadow_stats)
        
        # Panel
        pygame.draw.rect(self.screen, Colors.PANEL, stats_rect, border_radius=15)
        pygame.draw.rect(self.screen, Colors.DARK_BLUE, stats_rect, 4, border_radius=15)
        
        # Title bar
        title_bar_stats = pygame.Rect(stats_rect.x, stats_rect.y, stats_rect.width, 60)
        self.draw_gradient_background(Colors.DARK_BLUE, Colors.BLUE, title_bar_stats)
        title_text = fonts.large.render("Performance Summary", True, Colors.WHITE)
        self.screen.blit(title_text, (stats_rect.x + 30, stats_rect.y + 15))
        
        y_pos = stats_rect.y + 90
        
        accuracy = (self.correct_answers / self.total_questions * 100) if self.total_questions > 0 else 0
        
        stats = [
            ("Total Score:", f"{self.total_score} / {len(self.patient_cases) * 10}", Colors.DARK_GRAY),
            ("Cases Completed:", f"{self.cases_completed} / {len(self.patient_cases)}", Colors.DARK_GRAY),
            ("Correct Answers:", f"{self.correct_answers} / {self.total_questions}", Colors.DARK_GRAY),
            ("Accuracy:", f"{accuracy:.1f}%", Colors.DARK_BLUE if accuracy >= 80 else Colors.ORANGE)
        ]
        
        for label, value, color in stats:
            # Label
            label_surf = fonts.medium.render(label, True, color)
            self.screen.blit(label_surf, (stats_rect.x + 50, y_pos))
            
            # Value
            value_surf = fonts.medium.render(value, True, Colors.DARK_BLUE)
            value_rect = value_surf.get_rect(right=stats_rect.right - 50, centery=y_pos + 20)
            self.screen.blit(value_surf, value_rect)
            
            y_pos += 75
        
        # Performance message
        if accuracy >= 90:
            perf_text = "Outstanding! Excellent clinical decision-making!"
            perf_color = Colors.GREEN
        elif accuracy >= 75:
            perf_text = "Good performance! Keep practicing!"
            perf_color = Colors.BLUE
        elif accuracy >= 60:
            perf_text = "Fair performance. Review the protocols."
            perf_color = Colors.ORANGE
        else:
            perf_text = "Needs improvement. Review the cases and try again."
            perf_color = Colors.RED
        
        perf_bg = pygame.Rect(stats_rect.x + 30, stats_rect.bottom - 80, stats_rect.width - 60, 50)
        pygame.draw.rect(self.screen, (240, 240, 250), perf_bg, border_radius=8)
        pygame.draw.rect(self.screen, perf_color, perf_bg, 2, border_radius=8)
        
        perf_surf = fonts.medium.render(perf_text, True, perf_color)
        perf_rect = perf_surf.get_rect(center=perf_bg.center)
        self.screen.blit(perf_surf, perf_rect)
        
        # Buttons
        menu_btn = Button(WIDTH // 2 - 180, 690, 170, 60, "Main Menu", Colors.GRAY, Colors.DARK_GRAY)
        menu_btn.draw(self.screen)
        
        retry_btn = Button(WIDTH // 2 + 10, 690, 170, 60, "Try Again", Colors.GREEN, Colors.DARK_GREEN)
        retry_btn.draw(self.screen)
        
        return menu_btn, retry_btn
        
    def draw_game(self):
        try:
            # Gradient background
            self.draw_gradient_background(Colors.BACKGROUND, Colors.LIGHT_GRAY, 
                                         pygame.Rect(0, 0, WIDTH, HEIGHT))
            
            if not self.current_case:
                # Show error message if no case loaded
                error_text = "No case loaded. Returning to menu..."
                error_surf = fonts.large.render(error_text, True, Colors.RED)
                error_rect = error_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2))
                self.screen.blit(error_surf, error_rect)
                return None
            
            patient = self.current_case.patient
            
            # Determine patient status
            status = "normal"
            complaint_lower = patient.chief_complaint.lower()
            if "active" in complaint_lower or ("convulsions" in complaint_lower and "resolved" not in complaint_lower):
                status = "seizing"
            elif "resolved" in complaint_lower or "postictal" in complaint_lower.lower():
                status = "resolved"
            
            # Header with gradient
            header_rect = pygame.Rect(0, 0, WIDTH, 75)
            self.draw_gradient_background(Colors.DARK_BLUE, Colors.BLUE, header_rect)
            pygame.draw.line(self.screen, Colors.WHITE, (0, 75), (WIDTH, 75), 2)
            
            score_text = f"Score: {self.total_score} | Case: {self.current_case_index + 1}/{len(self.patient_cases)} | Correct: {self.correct_answers}/{self.total_questions}"
            score_surf = fonts.medium.render(score_text, True, Colors.WHITE)
            self.screen.blit(score_surf, (30, 25))
            
            # Draw components
            self.draw_patient_chart(patient)
            self.draw_patient_image(patient, status)
            
            if self.state == GameState.PLAYING:
                self.draw_question_and_options(self.current_case)
            elif self.state == GameState.FEEDBACK:
                self.draw_question_and_options(self.current_case)
                continue_btn = self.draw_feedback(self.current_case)
                return continue_btn
            
            return None
        except Exception as e:
            print(f"Error in draw_game: {e}")
            import traceback
            traceback.print_exc()
            error_text = f"Error: {str(e)}"
            error_surf = fonts.medium.render(error_text, True, Colors.RED)
            self.screen.blit(error_surf, (50, 50))
            return None
    
    def run(self):
        running = True
        
        while running:
            # Store button references for click detection
            start_btn_rect = None
            continue_btn_rect = None
            menu_btn_rect = None
            retry_btn_rect = None
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_pos = pygame.mouse.get_pos()
                    
                    if self.state == GameState.MENU:
                        # Start button rect: WIDTH // 2 - 180, 350, 360, 70
                        start_rect = pygame.Rect(WIDTH // 2 - 180, 350, 360, 70)
                        if start_rect.collidepoint(mouse_pos):
                            self.start_game()
                    elif self.state == GameState.FEEDBACK:
                        # Continue button rect: 820, 780, 540, 60
                        continue_rect = pygame.Rect(820, 780, 540, 60)
                        if continue_rect.collidepoint(mouse_pos):
                            self.next_case()
                    elif self.state == GameState.RESULTS:
                        # Menu button: WIDTH // 2 - 180, 690, 170, 60
                        menu_rect = pygame.Rect(WIDTH // 2 - 180, 690, 170, 60)
                        # Retry button: WIDTH // 2 + 10, 690, 170, 60
                        retry_rect = pygame.Rect(WIDTH // 2 + 10, 690, 170, 60)
                        if menu_rect.collidepoint(mouse_pos):
                            self.state = GameState.MENU
                        elif retry_rect.collidepoint(mouse_pos):
                            self.start_game()
            
            # Update animations
            self.animation_frame += 1
            
            # Draw
            if self.state == GameState.MENU:
                self.draw_menu()
            elif self.state == GameState.PLAYING or self.state == GameState.FEEDBACK:
                try:
                    self.draw_game()
                except Exception as e:
                    print(f"Error drawing game: {e}")
                    import traceback
                    traceback.print_exc()
                    # Show error on screen
                    error_surf = fonts.large.render(f"Error: {str(e)}", True, Colors.RED)
                    self.screen.blit(error_surf, (50, 50))
            elif self.state == GameState.RESULTS:
                self.draw_results()
            
            pygame.display.flip()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    try:
        game = Game()
        game.run()
    except Exception as e:
        print(f"Error running game: {e}")
        import traceback
        traceback.print_exc()
        pygame.quit()
        sys.exit(1)
