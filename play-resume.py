# Interactive Resume Builder Game
import pygame
import sys

# Color definitions
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (64, 64, 64)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)

# Initialize pygame
pygame.init()

# Screen dimensions - made smaller to fit most screens
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 500
LEFT_PANEL_WIDTH = 500
RIGHT_PANEL_WIDTH = 500

# Fonts
FONT_SMALL = pygame.font.SysFont("Arial", 14)
FONT_MEDIUM = pygame.font.SysFont("Arial", 16)
FONT_LARGE = pygame.font.SysFont("Arial", 20)
FONT_TITLE = pygame.font.SysFont("Arial", 24, bold=True)

# Resume categories
CATEGORIES = [
    "Heading", "Contact", "Summary", "Experience", "Education", "Skills",
    "Achievements", "Projects", "Publications", "Patents", "Certifications",
    "Languages", "Interests", "References"
]

# Button properties
BUTTON_WIDTH = 80
BUTTON_HEIGHT = 30
BUTTON_SPACING = 10
SECTION_HEIGHT = 60

class Button:
    def __init__(self, x, y, width, height, text, color=GRAY, text_color=WHITE):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.text_color = text_color
        self.hover_color = LIGHT_GRAY
        self.is_hovered = False
        
    def draw(self, screen):
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, BLACK, self.rect, 2)
        
        text_surface = FONT_SMALL.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                return True
        return False

class ResumeSection:
    def __init__(self, name, y_position):
        self.name = name
        self.y_position = y_position
        self.content = f"[{name} content will appear here]"
        self.is_visible = True
        self.is_editing = False
        self.edit_text = ""
        
        # Create buttons for this section - positioned in the right panel
        button_start_x = LEFT_PANEL_WIDTH + 20  # Start from left edge of right panel
        button_y = y_position + 15
        
        self.edit_button = Button(button_start_x, button_y, BUTTON_WIDTH, BUTTON_HEIGHT, "Edit", GREEN)
        self.add_button = Button(button_start_x + BUTTON_WIDTH + BUTTON_SPACING, button_y, BUTTON_WIDTH, BUTTON_HEIGHT, "Add", BLUE)
        self.delete_button = Button(button_start_x + 2 * (BUTTON_WIDTH + BUTTON_SPACING), button_y, BUTTON_WIDTH, BUTTON_HEIGHT, "Delete", RED)
        self.toggle_button = Button(button_start_x + 3 * (BUTTON_WIDTH + BUTTON_SPACING), button_y, BUTTON_WIDTH, BUTTON_HEIGHT, "Hide", YELLOW)
        
    def draw(self, screen):
        # Draw section background - positioned in the right panel
        section_x = LEFT_PANEL_WIDTH + 10
        section_color = LIGHT_GRAY if self.is_visible else DARK_GRAY
        pygame.draw.rect(screen, section_color, (section_x, self.y_position, RIGHT_PANEL_WIDTH - 20, SECTION_HEIGHT))
        pygame.draw.rect(screen, BLACK, (section_x, self.y_position, RIGHT_PANEL_WIDTH - 20, SECTION_HEIGHT), 2)
        
        # Draw section name
        name_surface = FONT_MEDIUM.render(self.name, True, BLACK if self.is_visible else WHITE)
        screen.blit(name_surface, (section_x + 10, self.y_position + 5))
        
        # Draw buttons only if section is visible
        if self.is_visible:
            self.edit_button.draw(screen)
            self.add_button.draw(screen)
            self.delete_button.draw(screen)
            self.toggle_button.draw(screen)
            
            # Update toggle button text
            self.toggle_button.text = "Hide" if self.is_visible else "Show"
    
    def handle_event(self, event):
        if not self.is_visible:
            return None
            
        if self.edit_button.handle_event(event):
            return ("edit", self.name)
        elif self.add_button.handle_event(event):
            return ("add", self.name)
        elif self.delete_button.handle_event(event):
            return ("delete", self.name)
        elif self.toggle_button.handle_event(event):
            return ("toggle", self.name)
        return None

class ResumeBuilder:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Interactive Resume Builder")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Create resume sections
        self.sections = {}
        for i, category in enumerate(CATEGORIES):
            y_pos = 50 + i * (SECTION_HEIGHT + 10)
            self.sections[category] = ResumeSection(category, y_pos)
        
        # Resume preview scroll
        self.scroll_offset = 0
        self.scroll_speed = 20
        
        # Control panel scroll
        self.control_scroll_offset = 0
        self.control_scroll_speed = 20
        
        # Input handling
        self.input_active = False
        self.input_text = ""
        self.current_editing_section = None
        
    def draw_resume_preview(self):
        # Draw left panel background
        pygame.draw.rect(self.screen, WHITE, (0, 0, LEFT_PANEL_WIDTH, SCREEN_HEIGHT))
        pygame.draw.rect(self.screen, BLACK, (0, 0, LEFT_PANEL_WIDTH, SCREEN_HEIGHT), 3)
        
        # Draw title
        title_surface = FONT_TITLE.render("Resume Preview", True, BLACK)
        self.screen.blit(title_surface, (20, 20))
        
        # Draw resume content
        y_offset = 60 - self.scroll_offset
        
        for category in CATEGORIES:
            section = self.sections[category]
            if section.is_visible:
                # Draw section header
                header_surface = FONT_LARGE.render(category, True, BLACK)
                self.screen.blit(header_surface, (20, y_offset))
                y_offset += 30
                
                # Draw section content
                content_lines = self.wrap_text(section.content, LEFT_PANEL_WIDTH - 40)
                for line in content_lines:
                    if y_offset > 0 and y_offset < SCREEN_HEIGHT - 50:
                        content_surface = FONT_MEDIUM.render(line, True, BLACK)
                        self.screen.blit(content_surface, (20, y_offset))
                    y_offset += 25
                
                y_offset += 20
    
    def draw_control_panel(self):
        # Draw right panel background
        pygame.draw.rect(self.screen, LIGHT_GRAY, (LEFT_PANEL_WIDTH, 0, RIGHT_PANEL_WIDTH, SCREEN_HEIGHT))
        pygame.draw.rect(self.screen, BLACK, (LEFT_PANEL_WIDTH, 0, RIGHT_PANEL_WIDTH, SCREEN_HEIGHT), 3)
        
        # Draw title
        title_surface = FONT_TITLE.render("Resume Controls", True, BLACK)
        self.screen.blit(title_surface, (LEFT_PANEL_WIDTH + 20, 20 - self.control_scroll_offset))
        
        # Draw sections with scroll offset
        for section in self.sections.values():
            # Temporarily adjust section position for scrolling
            original_y = section.y_position
            section.y_position = original_y - self.control_scroll_offset
            section.draw(self.screen)
            section.y_position = original_y  # Restore original position
    
    def wrap_text(self, text, max_width):
        """Wrap text to fit within max_width pixels"""
        words = text.split()
        lines = []
        current_line = ""
        
        for word in words:
            test_line = current_line + (" " if current_line else "") + word
            test_surface = FONT_MEDIUM.render(test_line, True, BLACK)
            
            if test_surface.get_width() <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                    current_line = word
                else:
                    lines.append(word)
        
        if current_line:
            lines.append(current_line)
        
        return lines
    
    def handle_input(self, event):
        if self.input_active and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                # Save the input
                if self.current_editing_section:
                    self.sections[self.current_editing_section].content = self.input_text
                self.input_active = False
                self.input_text = ""
                self.current_editing_section = None
            elif event.key == pygame.K_ESCAPE:
                # Cancel input
                self.input_active = False
                self.input_text = ""
                self.current_editing_section = None
            elif event.key == pygame.K_BACKSPACE:
                self.input_text = self.input_text[:-1]
            else:
                self.input_text += event.unicode
    
    def handle_action(self, action, section_name):
        if action == "edit":
            self.input_active = True
            self.current_editing_section = section_name
            self.input_text = self.sections[section_name].content
        elif action == "add":
            # For now, just add some sample content
            sample_content = {
                "Heading": "John Doe - Software Engineer",
                "Contact": "Email: john@example.com | Phone: (555) 123-4567",
                "Summary": "Experienced software engineer with 5+ years in full-stack development",
                "Experience": "Senior Developer at Tech Corp (2020-2024)",
                "Education": "BS Computer Science, University of Technology (2018)",
                "Skills": "Python, JavaScript, React, Node.js, SQL",
                "Achievements": "Led team of 5 developers, Improved system performance by 40%",
                "Projects": "E-commerce platform, Mobile app with 10k+ users",
                "Publications": "AI in Web Development - Tech Journal 2023",
                "Patents": "US Patent 123456 - Automated Testing System",
                "Certifications": "AWS Certified Developer, Google Cloud Professional",
                "Languages": "English (Native), Spanish (Fluent)",
                "Interests": "Open source contributions, Tech blogging, Photography",
                "References": "Available upon request"
            }
            self.sections[section_name].content = sample_content.get(section_name, f"Sample {section_name} content")
        elif action == "delete":
            self.sections[section_name].content = f"[{section_name} content will appear here]"
        elif action == "toggle":
            self.sections[section_name].is_visible = not self.sections[section_name].is_visible
    
    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                        self.running = False
                elif event.type == pygame.KEYDOWN:
                        # Handle scrolling
                        if event.key == pygame.K_UP:
                            self.scroll_offset = max(0, self.scroll_offset - self.scroll_speed)
                        elif event.key == pygame.K_DOWN:
                            self.scroll_offset += self.scroll_speed
                        elif event.key == pygame.K_LEFT:
                            self.control_scroll_offset = max(0, self.control_scroll_offset - self.control_scroll_speed)
                        elif event.key == pygame.K_RIGHT:
                            self.control_scroll_offset += self.control_scroll_speed
                        
                        # Handle input
                        self.handle_input(event)
                elif event.type == pygame.MOUSEBUTTONDOWN:
                        # Handle section button clicks
                        for section in self.sections.values():
                            # Adjust mouse position for control panel scrolling
                            adjusted_event = event
                            if hasattr(event, 'pos'):
                                adjusted_pos = (event.pos[0], event.pos[1] + self.control_scroll_offset)
                                adjusted_event = type(event)(event.type, event.dict)
                                adjusted_event.pos = adjusted_pos
                            
                            action = section.handle_event(adjusted_event)
                            if action:
                                self.handle_action(action[0], action[1])

                else:
                        # Handle button hover effects
                        for section in self.sections.values():
                            # Adjust mouse position for control panel scrolling
                            adjusted_event = event
                            if hasattr(event, 'pos'):
                                adjusted_pos = (event.pos[0], event.pos[1] + self.control_scroll_offset)
                                adjusted_event = type(event)(event.type, event.dict)
                                adjusted_event.pos = adjusted_pos
                            
                            section.handle_event(adjusted_event)
                
                # Draw everything
                self.screen.fill(WHITE)
                self.draw_resume_preview()
                self.draw_control_panel()
                
                # Draw input prompt if active
                if self.input_active:
                    input_rect = pygame.Rect(LEFT_PANEL_WIDTH + 20, SCREEN_HEIGHT - 100, RIGHT_PANEL_WIDTH - 40, 60)
                    pygame.draw.rect(self.screen, WHITE, input_rect)
                    pygame.draw.rect(self.screen, BLACK, input_rect, 2)
                    
                    prompt_text = f"Editing {self.current_editing_section}:"
                    prompt_surface = FONT_MEDIUM.render(prompt_text, True, BLACK)
                    self.screen.blit(prompt_surface, (input_rect.x + 10, input_rect.y + 5))
                    
                    input_surface = FONT_MEDIUM.render(self.input_text, True, BLACK)
                    self.screen.blit(input_surface, (input_rect.x + 10, input_rect.y + 25))
                    
                    help_text = "Press Enter to save, Escape to cancel"
                    help_surface = FONT_SMALL.render(help_text, True, GRAY)
                    self.screen.blit(help_surface, (input_rect.x + 10, input_rect.y + 45))
                
                # Draw scroll instructions
                scroll_text = "Scroll: ↑↓ (resume) ←→ (controls)"
                scroll_surface = FONT_SMALL.render(scroll_text, True, GRAY)
                self.screen.blit(scroll_surface, (10, SCREEN_HEIGHT - 20))
                
                pygame.display.flip()
                self.clock.tick(60)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = ResumeBuilder()
    game.run()