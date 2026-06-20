#### IMPORTS
import sys
from random import choice, randint

import pygame
from core.settings import *
from core.support import *
from entities import (
    AnimatedSprite,
    Cloud,
    Coin,
    CollidableBlock,
    CrabMonster,
    Generic,
    ParticleEffect,
    Player,
    ShootMonster,
    Spikes,
)
from pygame.image import load as loadImage
from pygame.math import Vector2 as vector
from pygame.mouse import (
    get_pressed as mouse_buttons,  # mouse_buttons() will return  bool (if_left_mouse_button_is_pressed, if_middle_mouse_button_is_pressed, if_right_mouse_button_is_pressed)
)
from qcge import QuantumCircuitGrid

from scenes.camera import CameraGroup
from scenes.dialog_box import DialogBox

# Gate art + circuit cursor live in QuantaVania's own assets folder; point qcge at
# it. backend="auto" => real Qiskit on desktop, pure-Python sim in the browser.
QC_GRID_ASSETS = 'graphics/quantum_circuit_gates'


class CustomLevel:
    def __init__(self, current_level, new_max_level, level_grid, switch, create_overworld, asset_dictionary, audio):
        self.level_display_surface = pygame.display.get_surface()
        self.switch = switch
        self.level_grid = level_grid

        ## Overworld
        self.create_overworld = create_overworld
        self.current_level = current_level
        self.new_max_level = new_max_level

        ## QuantumCircuitGrid (qcge). WASD drives the circuit cursor, leaving the
        ## arrow keys free for player movement.
        self.num_qubits = self.current_level + 1 if self.current_level < 3 else 3
        if self.current_level == 0:
            self.qc_grid = QuantumCircuitGrid((30, 30), 1, 3, assets_path=QC_GRID_ASSETS, movement_keys="wasd")
        elif self.current_level == 1:
            self.qc_grid = QuantumCircuitGrid((30, 30), 2, 4, assets_path=QC_GRID_ASSETS, movement_keys="wasd")
        elif self.current_level == 2:
            self.qc_grid = QuantumCircuitGrid((30, 30), 3, 5, assets_path=QC_GRID_ASSETS, movement_keys="wasd")
        else:
            self.qc_grid = QuantumCircuitGrid((30, 30), 3, 6, assets_path=QC_GRID_ASSETS, movement_keys="wasd")

        ## Objects/Sprites: Player, Trees, Qubit Bullets
        self.all_sprites = CameraGroup()
        self.coin_sprites = pygame.sprite.Group()
        self.damage_sprites = pygame.sprite.Group()  ## Sprites of Enemies which will cause damage to player
        self.destroyable_enemies_sprites = (
            pygame.sprite.Group()
        )  ## Sprites of Enemies which will can be destroyed by player qubit bullet
        self.collision_sprites = pygame.sprite.Group()
        self.shoot_monster_sprites = pygame.sprite.Group()
        self.qubit_bullet_sprites = pygame.sprite.Group()
        # self.explosion_sprites = pygame.sprite.Group()

        ## UI
        self.bg_lvl1 = loadImage("graphics/background/1.png")
        self.health_bar = loadImage("graphics/ui/health_bar.png").convert_alpha()
        self.shield_bar = loadImage("graphics/ui/shield_bar.png").convert_alpha()
        self.qubit_icon = loadImage("graphics/ui/qubit.png").convert_alpha()
        self.qubit_icon_rect = self.qubit_icon.get_rect(topleft=(1190, 80))
        self.font = pygame.font.Font("graphics/ui/ARCADEPI.TTF", 20)
        self.bar_max_width = 152
        self.health_bar_topleft = (1230 - self.bar_max_width, 29)
        self.shield_bar_topleft = (1230 - self.bar_max_width, 69)
        self.bar_height = 4

        ## Dialog Box (levels added via the editor have no scripted dialogue -> [])
        self.dialog_box_active = False
        self.level_dialogues = LEVEL_DIALOGUES.get(f'level_{self.current_level}', [])
        self.dialog_box = DialogBox(
            800, 400, (250, 150), self.level_display_surface, self.level_dialogues, self.dialog_box_active
        )

        ## Build Level
        self.build_level(level_grid, self.num_qubits, asset_dictionary, audio['jump'])

        ## Level Limits
        self.level_limits = {
            'left': -WINDOW_WIDTH,
            'right': (sorted(list(self.level_grid['terrain'].keys()), key=lambda pos: pos[0])[-1])[0] + 500
            if level_grid['terrain']
            else 1800,  # x of rightmost terrain tile + offset(500)
        }

        ## Additional Stuffs
        self.particles_surfaces = asset_dictionary['particles']
        self.cloud_surfaces = asset_dictionary['clouds']
        # Spawn a cloud every 2s. pygame.time.set_timer is NOT implemented in
        # pygbag/WASM, so accumulate dt manually instead of using a USEREVENT timer.
        self.cloud_spawn_interval = 2.0
        self._cloud_accum = 0.0
        self.startup_clouds()

        ## Sounds
        self.bg_music = audio['music']
        self.bg_music.set_volume(0.3)
        self.bg_music.play(loops=-1)

        self.coin_sound = audio['coin']
        self.coin_sound.set_volume(0.2)

        self.hit_sound = audio['hit']
        self.hit_sound.set_volume(0.3)

    ### DRAW LEVEL
    def build_level(self, level_grid, num_qubits, asset_dictionary, jump_sound):

        for layer_name, layer in level_grid.items():
            for pos, data in layer.items():
                if layer_name == 'terrain':
                    Generic(pos, asset_dictionary['land'][data], [self.all_sprites, self.collision_sprites])

                if layer_name == 'water':
                    if data == 'top':
                        # animated sprite
                        AnimatedSprite(asset_dictionary['water top'], pos, self.all_sprites, LEVEL_LAYERS['water'])
                    else:
                        # plain water (not animated)
                        Generic(pos, asset_dictionary['water bottom'], self.all_sprites, LEVEL_LAYERS['water'])

                match data:
                    case 0:  # player
                        self.player = Player(
                            pos,
                            asset_dictionary['player'],
                            self.all_sprites,
                            self.collision_sprites,
                            jump_sound,
                            self.qubit_bullet_sprites,
                        )
                    case 1:  # sky
                        self.horizon_y = pos[1]
                        self.all_sprites.horizon_y = pos[1]

                    ## Coins
                    case 4:  # gold coin
                        Coin('gold', asset_dictionary['gold'], pos, [self.all_sprites, self.coin_sprites])
                    case 5:  # silver coin
                        Coin('silver', asset_dictionary['silver'], pos, [self.all_sprites, self.coin_sprites])
                    case 6:  # diamond coin
                        Coin('diamond', asset_dictionary['diamond'], pos, [self.all_sprites, self.coin_sprites])

                    ## Enemies
                    case 7:  # Spikes
                        Spikes(asset_dictionary['spikes'], pos, [self.all_sprites, self.damage_sprites])
                    case 8:  # CrabMonster
                        CrabMonster(
                            asset_dictionary['crab_monster'],
                            pos,
                            [self.all_sprites, self.destroyable_enemies_sprites],
                            self.collision_sprites,
                            self.all_sprites,
                            self.num_qubits,
                        )
                    case 9:  # ShootMonster pointing left
                        ShootMonster(
                            orientation='left',
                            assets=asset_dictionary['shoot_monster'],
                            position=pos,
                            group=[self.all_sprites, self.collision_sprites, self.shoot_monster_sprites],
                            damage_sprites=self.damage_sprites,
                            num_qubits=num_qubits,
                        )
                    case 10:  # ShootMonster pointing right
                        ShootMonster(
                            orientation='right',
                            assets=asset_dictionary['shoot_monster'],
                            position=pos,
                            group=[self.all_sprites, self.collision_sprites, self.shoot_monster_sprites],
                            damage_sprites=self.damage_sprites,
                            num_qubits=num_qubits,
                        )
                    # (ii) They need to know where the player is

                    ## Foreground QComp Trees
                    case 11:  # small qcomp fg
                        AnimatedSprite(asset_dictionary['qcomps']['small_fg'], pos, self.all_sprites)
                        CollidableBlock(
                            pos, (76, 50), [self.collision_sprites]
                        )  # Invisible because CollidableBlock is not added to to self.all_sprites and CollidableBlock iself do not have any draw method which can be called through self.collision_sprites
                    case 12:  # large qcomp fg
                        AnimatedSprite(asset_dictionary['qcomps']['large_fg'], pos, self.all_sprites)
                        CollidableBlock(pos, (76, 50), [self.collision_sprites])  ## Hit & Trail Values
                    case 13:  # left qcomp fg
                        AnimatedSprite(asset_dictionary['qcomps']['left_fg'], pos, self.all_sprites)
                        CollidableBlock(pos, (76, 50), [self.collision_sprites])
                    case 14:  # right qcomp fg
                        AnimatedSprite(asset_dictionary['qcomps']['right_fg'], pos, self.all_sprites)
                        CollidableBlock(pos + vector(50, 0), (76, 50), [self.collision_sprites])

                    ## Background QComp Trees
                    case 15:  # small qcomp bg
                        AnimatedSprite(
                            asset_dictionary['qcomps']['small_bg'], pos, self.all_sprites, LEVEL_LAYERS['bg']
                        )
                    case 16:  # large qcomp bg
                        AnimatedSprite(
                            asset_dictionary['qcomps']['large_bg'], pos, self.all_sprites, LEVEL_LAYERS['bg']
                        )
                    case 17:  # left qcomp bg
                        AnimatedSprite(asset_dictionary['qcomps']['left_bg'], pos, self.all_sprites, LEVEL_LAYERS['bg'])
                    case 18:  # right qcomp bg
                        AnimatedSprite(
                            asset_dictionary['qcomps']['right_bg'], pos, self.all_sprites, LEVEL_LAYERS['bg']
                        )

        for sprite in self.shoot_monster_sprites:
            sprite.player = self.player

    def create_cloud(self):
        ## Create New Clouds on the right side of window
        cloud_surface = choice(
            self.cloud_surfaces
        )  # randomly select a cloud from all types of cloud surfaces available
        cloud_surface = (
            pygame.transform.scale2x(cloud_surface) if randint(0, 5) > 3 else cloud_surface
        )  # scale this cloud surfaces by 2x randomly
        x = self.level_limits['right'] + randint(100, 300)
        y = self.horizon_y - randint(-50, 600)
        Cloud((x, y), cloud_surface, self.all_sprites, self.level_limits['left'])

    def startup_clouds(self):  # To have some clouds initially as we start the editor
        for _ in range(20):
            cloud_surface = choice(
                self.cloud_surfaces
            )  # randomly select a cloud from all types of cloud surfaces available
            cloud_surface = (
                pygame.transform.scale2x(cloud_surface) if randint(0, 4) < 2 else cloud_surface
            )  # scale this cloud surfaces by 2x randomly
            x = randint(self.level_limits['left'], self.level_limits['right'])
            y = self.horizon_y - randint(-50, 600)
            Cloud((x, y), cloud_surface, self.all_sprites, self.level_limits['left'])

    ## UI
    def show_health(self, current, full):
        self.level_display_surface.blit(self.health_bar, (1070, 0))
        current_health_ratio = current / full
        current_bar_width = self.bar_max_width * current_health_ratio
        health_bar_rect = pygame.Rect(self.health_bar_topleft, (current_bar_width, self.bar_height))
        pygame.draw.rect(self.level_display_surface, HEALTH_BAR_COLOR, health_bar_rect)

    def show_shield(self, current, full):
        self.level_display_surface.blit(self.shield_bar, (1070, 40))
        current_shield_ratio = current / full
        current_bar_width = self.bar_max_width * current_shield_ratio
        health_bar_rect = pygame.Rect(self.shield_bar_topleft, (current_bar_width, self.bar_height))
        pygame.draw.rect(self.level_display_surface, SHIELD_BAR_COLOR, health_bar_rect)

    def show_coin(self, amount):
        self.level_display_surface.blit(self.qubit_icon, self.qubit_icon_rect)
        coint_amount_surface = self.font.render(str(amount), False, STATS_TEXT_COLOR)
        coint_amount_rect = coint_amount_surface.get_rect(
            midright=(self.qubit_icon_rect.left + 15, self.qubit_icon_rect.centery)
        )
        self.level_display_surface.blit(coint_amount_surface, coint_amount_rect)

    ### MECHANICS
    def get_coins(self):
        collided_coins = pygame.sprite.spritecollide(
            self.player, self.coin_sprites, True
        )  # spritecolide(sprite, group, dokill)
        for sprite in collided_coins:
            self.coin_sound.play()
            ParticleEffect(self.particles_surfaces, sprite.rect.center, self.all_sprites)

            ## Reward qubit-bullets based on the coin type collected
            if sprite.coin_type == 'gold':
                self.player.qubit_bullets += 5
            if sprite.coin_type == 'silver':
                self.player.qubit_bullets += 2
            if sprite.coin_type == 'diamond':
                self.player.qubit_bullets += 10

    def get_damage(self):
        collision_sprites = pygame.sprite.spritecollide(
            self.player, self.damage_sprites, True, pygame.sprite.collide_mask
        )
        if collision_sprites:
            self.hit_sound.play()
            self.player.damage()

        collision_destroyable_sprites = pygame.sprite.spritecollide(
            self.player, self.destroyable_enemies_sprites, False, pygame.sprite.collide_mask
        )
        if collision_destroyable_sprites:
            self.hit_sound.play()
            for destroyable_enemy in collision_destroyable_sprites:
                enemy_center = destroyable_enemy.rect.centery
                enemy_top = destroyable_enemy.rect.top
                player_bottom = self.player.rect.bottom
                if enemy_top < player_bottom < enemy_center and self.player.direction[1] >= 0:
                    self.player.direction[1] = -1

                    dot_product_value = self.calculate_dot_product(
                        self.player.quantum_state, destroyable_enemy.state, self.num_qubits
                    )
                    if dot_product_value == 0:
                        if destroyable_enemy.health > 0:
                            destroyable_enemy.health -= min(destroyable_enemy.health, 30)
                    else:
                        if destroyable_enemy.health < destroyable_enemy.max_health:
                            destroyable_enemy.health += min(destroyable_enemy.max_health - destroyable_enemy.health, 10)

                else:
                    self.player.damage()

    def calculate_dot_product(self, hero_state, enemy_state, num_qubits):
        hero_state = bin(hero_state)[2:].zfill(num_qubits)
        enemy_state = bin(enemy_state)[2:].zfill(num_qubits)

        if len(hero_state) != len(enemy_state):
            raise ValueError("Bit strings must have the same length for dot product calculation!")

        dot_product = sum(int(bit1) * int(bit2) for bit1, bit2 in zip(hero_state, enemy_state, strict=False))
        return dot_product

    def destroy_enemy(self):
        for qubit_bullet in self.qubit_bullet_sprites:
            for destroyable_enemy in self.destroyable_enemies_sprites:
                if qubit_bullet.rect.colliderect(destroyable_enemy.rect) and pygame.sprite.collide_mask(
                    qubit_bullet, destroyable_enemy
                ):
                    dot_product_value = self.calculate_dot_product(
                        qubit_bullet.qubit_bullet_state, destroyable_enemy.state, self.num_qubits
                    )
                    if dot_product_value == 0:
                        if destroyable_enemy.health > 0:
                            destroyable_enemy.health -= min(destroyable_enemy.health, 30)
                    else:
                        if destroyable_enemy.health < destroyable_enemy.max_health:
                            destroyable_enemy.health += min(destroyable_enemy.max_health - destroyable_enemy.health, 10)
                    qubit_bullet.kill()

    def check_death(self):
        if self.player.position.y > WINDOW_HEIGHT or self.player.health_damage >= 100:
            self.bg_music.stop()
            self.create_overworld(self.current_level, 0)

    def check_win(self):
        if (
            self.player.position.x
            >= (sorted(list(self.level_grid['terrain'].keys()), key=lambda pos: pos[0])[-1])[0] - 100
        ):
            self.bg_music.stop()
            self.create_overworld(self.current_level, self.new_max_level)

    def event_loop(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.bg_music.stop()
                # Return to the overworld on this same node, without unlocking anything.
                self.create_overworld(self.current_level, 0)

            if not self.dialog_box_active:
                # Player Movement
                self.player.input()

                # Quantum Grid Inputs (M / N are free here - qcge ignores them)
                if event.type == pygame.KEYDOWN:
                    self.qc_grid.handle_input(event.key)
                    # Keyboard equivalents for touchpad/no-mouse play:
                    if event.key == pygame.K_m:  # M = measure (set state)
                        self.set_player_state()
                    elif event.key == pygame.K_n:  # N = shoot a qubit bullet
                        self.shoot_qubit_bullet()

                # Shoot Qubit Bullets (right-click) and set player state (left-click)
                if event.type == pygame.MOUSEBUTTONDOWN and mouse_buttons()[2]:
                    self.shoot_qubit_bullet()

                if event.type == pygame.MOUSEBUTTONDOWN and mouse_buttons()[0]:
                    self.set_player_state()

                # Exit Dialog Box
                if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                    if self.dialog_box.is_active:
                        self.dialog_box.next_message()

    def run_quantum_circuit(self):
        """Measure the player's current circuit once and return the basis state
        as an int. Backend-agnostic via qcge (real Qiskit on desktop, pure-Python
        sim in the browser)."""
        counts = self.qc_grid.get_counts(shots=1)
        measured_bitstring = next(iter(counts))
        return int(measured_bitstring, 2)

    def set_player_state(self):
        """Measure the circuit and store the result as the player's state
        (left-click / M key)."""
        self.player.quantum_state = self.run_quantum_circuit()

    def shoot_qubit_bullet(self):
        """Measure the circuit and fire a qubit bullet with that state
        (right-click / N key). No-op when out of bullets."""
        if self.player.qubit_bullets <= 0:
            return
        qubit_bullet_state = self.player.quantum_state = self.run_quantum_circuit()
        num_qubits = self.current_level + 1 if self.current_level < 3 else 3
        self.qubit_bullet_sprites.add(self.player.create_qubit_bullet(qubit_bullet_state, num_qubits))
        self.player.qubit_bullets -= 1

    def run(self, dt):
        ## update
        self.event_loop()
        # Spawn clouds on a dt accumulator (WASM has no set_timer).
        self._cloud_accum += dt
        if self._cloud_accum >= self.cloud_spawn_interval:
            self._cloud_accum = 0.0
            self.create_cloud()
        self.all_sprites.update(dt)
        # Per-frame refresh of the circuit grid (repositions tiles + reloads gate
        # images). NB: in qcge, run() *simulates* the circuit and returns a result;
        # the per-frame visual refresh is update(). Simulation happens only on a
        # shot (run_quantum_circuit -> get_counts).
        self.qc_grid.update()
        self.get_coins()
        self.get_damage()
        self.destroy_enemy()
        self.check_death()
        self.check_win()
        self.qubit_bullet_sprites.update(dt)

        ## draw
        # Background
        self.level_display_surface.fill(SKY_COLOR)
        level_bg = pygame.transform.scale(self.bg_lvl1, (1280, 720))
        self.level_display_surface.blit(level_bg, (0, 0))
        self.create_cloud()
        self.all_sprites.custom_draw(self.player)
        # Qubit Bullets
        self.qubit_bullet_sprites.draw(self.level_display_surface)
        # UI
        self.qc_grid.draw(self.level_display_surface)
        self.show_health(self.player.health_damage, self.player.max_health_damage)
        self.show_shield(self.player.shield_damage, self.player.max_shield_damage)
        self.show_coin(self.player.qubit_bullets)

        # self.dialog_box.run()
