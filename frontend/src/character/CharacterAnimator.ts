import { PlayerAnimation, PlayerObject } from 'skinview3d';
import { AssistantState } from '../types';

/**
 * Unified Minecraft Java Edition compatible animation state machine for CHASE.
 * Rotates rigid rectangular limbs strictly from shoulder & hip pivots and cleanly
 * resets body parts on state transitions so animations never fight each other.
 */
export class ChaseCharacterAnimator extends PlayerAnimation {
  private _state: AssistantState = 'idle';
  private _jumpVelocity = 0;
  private _jumpY = 0;
  private _isGrounded = true;

  get state(): AssistantState {
    return this._state;
  }

  setState(next: AssistantState) {
    if (this._state !== next) {
      this._state = next;
      if (next === 'jumping') {
        this._jumpVelocity = 18;
        this._jumpY = 0;
        this._isGrounded = false;
      } else {
        this._jumpVelocity = 0;
        this._jumpY = 0;
        this._isGrounded = true;
      }
    }
  }

  protected animate(player: PlayerObject, delta: number): void {
    const t = this.progress;
    const skin = player.skin;

    // Reset all transforms cleanly so states never leak rotations into each other
    skin.resetJoints();
    player.position.set(0, 0, 0);
    player.rotation.set(0, 0, 0);

    switch (this._state) {
      case 'idle': {
        // Subtle breathing arm sway & occasional smooth look-around pause
        const lookPhase = (t * 0.45) % (Math.PI * 2);
        const look = Math.sin(lookPhase) > 0.45 ? Math.sin(lookPhase * 2) * 0.25 : 0;
        skin.head.rotation.y = Math.sin(t * 0.7) * 0.08 + look;
        skin.head.rotation.x = Math.sin(t * 1.1) * 0.03;
        skin.leftArm.rotation.x = Math.sin(t * 1.8) * 0.05;
        skin.rightArm.rotation.x = -Math.sin(t * 1.8) * 0.05;
        skin.leftArm.rotation.z = -0.04 - Math.cos(t * 1.8) * 0.02;
        skin.rightArm.rotation.z = 0.04 + Math.cos(t * 1.8) * 0.02;
        break;
      }

      case 'walking': {
        // Classic Minecraft rigid shoulder/hip stride synchronized with movement
        const cycle = t * 5.2;
        const swing = Math.sin(cycle) * 0.68;
        skin.leftArm.rotation.x = swing;
        skin.rightArm.rotation.x = -swing;
        skin.leftLeg.rotation.x = -swing;
        skin.rightLeg.rotation.x = swing;
        skin.head.rotation.y = Math.sin(cycle * 0.5) * 0.05;
        player.position.y = Math.abs(Math.sin(cycle)) * 0.45;
        break;
      }

      case 'running': {
        // Faster stride intensity & frequency, rigid limbs, slight forward lean
        const cycle = t * 9.5;
        const swing = Math.sin(cycle) * 1.05;
        skin.leftArm.rotation.x = swing;
        skin.rightArm.rotation.x = -swing;
        skin.leftLeg.rotation.x = -swing * 1.05;
        skin.rightLeg.rotation.x = swing * 1.05;
        skin.body.rotation.x = 0.14;
        skin.head.rotation.x = -0.1;
        player.position.y = Math.abs(Math.sin(cycle)) * 0.85;
        break;
      }

      case 'jumping': {
        // Vertical velocity + gravity + landing compression
        const dt = Math.min(delta, 0.05);
        this._jumpVelocity -= 48 * dt;
        this._jumpY += this._jumpVelocity * dt;
        if (this._jumpY <= 0) {
          this._jumpY = 0;
          this._isGrounded = true;
          // Brief landing crouch before launching again in continuous preview
          this._jumpVelocity = 19;
          this._isGrounded = false;
        }
        player.position.y = this._jumpY;
        const airRatio = Math.min(1, this._jumpY / 4);
        skin.leftArm.rotation.x = -0.9 * airRatio;
        skin.rightArm.rotation.x = -0.9 * airRatio;
        skin.leftArm.rotation.z = -0.25 * airRatio;
        skin.rightArm.rotation.z = 0.25 * airRatio;
        skin.leftLeg.rotation.x = 0.35 * airRatio;
        skin.rightLeg.rotation.x = -0.35 * airRatio;
        break;
      }

      case 'sneaking': {
        // Authentic Minecraft crouch posture
        player.position.y = -2.2;
        skin.body.rotation.x = 0.42;
        skin.head.position.y = 5.5;
        skin.head.position.z = 1.5;
        skin.leftArm.rotation.x = 0.28 + Math.sin(t * 2) * 0.04;
        skin.rightArm.rotation.x = 0.28 - Math.sin(t * 2) * 0.04;
        skin.leftLeg.position.z = 2.0;
        skin.rightLeg.position.z = 2.0;
        skin.leftLeg.rotation.x = -0.25;
        skin.rightLeg.rotation.x = -0.25;
        break;
      }

      case 'sitting':
      case 'interacting': {
        // Legs pitched 90 deg forward, body seated, active arms typing/interacting
        player.position.y = -5.5;
        skin.leftLeg.rotation.x = -Math.PI / 2;
        skin.rightLeg.rotation.x = -Math.PI / 2;
        skin.leftLeg.position.y = -4.5;
        skin.rightLeg.position.y = -4.5;
        skin.leftLeg.position.z = 4.0;
        skin.rightLeg.position.z = 4.0;
        const typeSpeed = this._state === 'interacting' ? 12 : 7;
        skin.leftArm.rotation.x = -0.85 + Math.sin(t * typeSpeed) * 0.14;
        skin.rightArm.rotation.x = -0.85 + Math.cos(t * typeSpeed) * 0.14;
        skin.head.rotation.x = 0.18 + Math.sin(t * 2) * 0.04;
        break;
      }

      case 'thinking': {
        skin.head.rotation.x = -0.18;
        skin.head.rotation.y = -0.24;
        skin.head.rotation.z = 0.08;
        skin.rightArm.rotation.x = -1.65;
        skin.rightArm.rotation.z = -0.32;
        skin.leftArm.rotation.x = 0.12;
        break;
      }

      case 'speaking': {
        // Conversational gestures + rhythmic head nod
        skin.head.rotation.x = Math.sin(t * 6.5) * 0.08;
        skin.head.rotation.y = Math.cos(t * 3.2) * 0.14;
        skin.rightArm.rotation.x = -0.65 + Math.sin(t * 5) * 0.35;
        skin.rightArm.rotation.z = 0.18;
        skin.leftArm.rotation.x = -0.3 + Math.cos(t * 4.5) * 0.22;
        skin.leftArm.rotation.z = -0.12;
        break;
      }

      case 'listening': {
        skin.head.rotation.z = 0.15;
        skin.head.rotation.y = 0.18;
        skin.head.rotation.x = -0.05;
        skin.leftArm.rotation.x = -0.18;
        skin.rightArm.rotation.x = -0.18;
        skin.leftArm.rotation.z = -0.1;
        skin.rightArm.rotation.z = 0.1;
        break;
      }

      case 'happy':
      case 'celebrating':
      case 'success':
      case 'victory': {
        player.position.y = Math.abs(Math.sin(t * 7)) * 3.2;
        skin.leftArm.rotation.x = -2.4;
        skin.rightArm.rotation.x = -2.4;
        skin.leftArm.rotation.z = -0.35 + Math.sin(t * 7) * 0.15;
        skin.rightArm.rotation.z = 0.35 - Math.sin(t * 7) * 0.15;
        skin.head.rotation.x = -0.16;
        break;
      }

      case 'sleeping': {
        // Horizontal resting position on pedestal/ground
        player.rotation.x = -Math.PI / 2;
        player.position.y = -11.5;
        player.position.z = 6.0;
        skin.leftArm.rotation.z = -0.08;
        skin.rightArm.rotation.z = 0.08;
        skin.head.rotation.y = Math.sin(t * 1.2) * 0.05;
        break;
      }

      case 'waking': {
        // Morning stretch reaching high!
        player.position.y = Math.sin(t * 3) * 0.5;
        skin.head.rotation.x = -0.22;
        skin.leftArm.rotation.x = -2.6 + Math.sin(t * 4) * 0.15;
        skin.rightArm.rotation.x = -2.6 + Math.sin(t * 4) * 0.15;
        skin.leftArm.rotation.z = -0.28;
        skin.rightArm.rotation.z = 0.28;
        break;
      }

      case 'greeting': {
        skin.head.rotation.y = 0.12;
        skin.rightArm.rotation.x = -2.2;
        skin.rightArm.rotation.z = 0.35 + Math.sin(t * 8) * 0.35;
        skin.leftArm.rotation.x = 0.08;
        break;
      }

      case 'turning': {
        player.rotation.y = Math.sin(t * 2.5) * 0.85;
        skin.head.rotation.y = Math.sin(t * 2.5) * 0.35;
        const step = Math.sin(t * 6) * 0.3;
        skin.leftLeg.rotation.x = step;
        skin.rightLeg.rotation.x = -step;
        break;
      }

      case 'error': {
        skin.head.rotation.z = Math.sin(t * 4) * 0.2;
        skin.head.rotation.y = Math.cos(t * 3) * 0.18;
        skin.rightArm.rotation.x = -2.1;
        skin.rightArm.rotation.z = -0.15;
        break;
      }

      default:
        break;
    }
  }
}
