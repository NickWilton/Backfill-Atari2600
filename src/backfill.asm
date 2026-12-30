; Backfill: an original dig-and-trap game for the Atari 2600
; 16 KB ROM + 2 KB RAM on an E7 cartridge. No processor in the cartridge.
        processor 6502
        include "defs.asm"
        include "sounds.inc"
        include "tiles.asm"
        include "rows.asm"
        include "bar.asm"
TOPTIME = 45                    ; blank time above and below the picture, in 64-cycle steps
BOTTIME = 43

; Calls into another bank. Each piece sits at the same address in both banks, so the program carries
; on in the other one straight after the switch.
FARCALLS = $F7E0
        mac farbetween          ; bank 0 -> 6
        lda BANK+6
        jsr Between
        lda BANK+0
        rts
        endm
        mac farsound            ; bank 6 -> 0
        lda BANK+0
        jsr SoundTick
        lda BANK+6
        rts
        endm
        mac farplan             ; bank 2 -> 1
        lda BANK+1
        jsr PlanRows
        lda BANK+2
        rts
        endm
        mac fartick             ; bank 2 -> 6
        lda BANK+6
        jsr Tick
        lda BANK+2
        rts
        endm
        mac farlevel            ; bank 0 -> 4
        ldx BANK+4
        jsr Unpack
        ldx BANK+0
        rts
        endm
        mac farscene            ; bank 6 -> 3
        lda BANK+3
        jsr Scene
        lda BANK+6
        rts
        endm
        mac farstage            ; bank 3 -> 5
        lda BANK+5
        jsr Stage
        lda BANK+3
        rts
        endm
FarBetween = FARCALLS
FarScene   = FARCALLS-10
FarStage   = FarScene-10
FarPlan    = FARCALLS
FarSound   = FARCALLS+10
FarTick    = FARCALLS+20
FarLevel   = $F7D5              ; bank 0 -> 4, see unpack.asm. No RTS may be at $F7FF: the 6502 also reads the byte after
                                ; it, and reading $F800 changes the cartridge RAM

; ==== Bank 0: the level loader and the sound ================================
        org 0
        rorg $F000
        include "levels.asm"
        include "sound.asm"
        include "sound.inc"
        echo "bank 0 free:", LevelTile-*
        ds FarLevel-8-*,$EA
LevelTile  lda #0               ; the next tile -> A
        .byte $2C               ; skips the next lda
LevelSeven lda #$02             ; the next seven bits
        .byte $2C
LevelFive  lda #$08             ; the next five bits
LevelCall                       ; A = $80: start a level
        farlevel
        ds FARCALLS-*,$EA
        farbetween
        farsound
        ds $F800-*,$EA
        rend

; ==== Bank 1: game logic ====================================================
        org $0800
        rorg $F000
        include "hud.asm"
        include "game.asm"
        include "player.asm"
        include "holes.asm"
        include "plan.asm"
        include "tables.inc"
        echo "bank 1 free:", FarPlan-*
        ds FarPlan-*,$EA
        farplan
; One line further up (see MoveDown): it fills space that only other banks need
        subroutine
MoveUp  dec jackY
        dec offY
        lda offY
        cmp #$F9                ; -7
        bne .ret
        jmp FindCell
.ret    rts
        ds $F800-*,$EA
        rend

; ==== Bank 2: guards ========================================================
        org $1000
        rorg $F000
        include "guards.asm"
        mapreading G
        mapwriting G
        rowfree G
        rowscans G,gRow,gCol,rOff,rCol
        include "tables2.inc"
        farfromjack
        echo "bank 2 free:", FarPlan-*
        ds FarPlan-*,$EA
        farplan
        ds FarTick-*,$EA
        fartick
        ds $F800-*,$EA
        rend

; ==== Bank 3: how guards choose where to go ==================================
        org $1800
        rorg $F000
        include "think.asm"
        mapreading T
        rowscans T,tRow,tCol,gCol,tCol
        include "scene.asm"
        echo "bank 3 free:", FarStage-*
        ds FarStage-*,$EA
        farstage
        farscene
        ds $F800-*,$EA
        rend

; ==== Bank 4: the levels ====================================================
        org $2000
        rorg $F000
        include "levels.inc"
        include "unpack.asm"
        echo "bank 4 free:", FarLevel-*
        ds FarLevel-*,$EA
        farlevel
        ds $F800-*,$EA
        rend

; ==== Bank 5: the ending, and room to grow ==================================
        org $2800
        rorg $F000
        include "ending.asm"
        echo "bank 5 free:", FarStage-*
        ds FarStage-*,$EA
        farstage
        include "ending.inc"
        ds $F800-*,$EA
        rend

; ==== Bank 6: title, score, sound ===========================================
        org $3000
        rorg $F000
        include "logo.asm"
        barkernel DrawBar,HUD,10,0,0
        echo "bank 6 free before the logo:", $F100-*
        ds $F100-*,$EA          ; the logo must start a page
        include "front.inc"
        include "front.asm"
        echo "bank 6 free:", FarScene-*
        ds FarScene-*,$EA
        farscene
        farbetween
        farsound
        fartick
        ds $F800-*,$EA
        rend

; ==== Always present: the screen, sprite painting and the main loop =========
        org $3800
        rorg $F800
        ds $200,$EA             ; hidden behind the 256-byte RAM window
        include "kernel.asm"
        include "paint.asm"

start   cld
        ldx #STACK
        txs
        lda BANK+0
        jsr PowerOn
load    lda BANK+0
        jsr LoadLevel           ; about 15 black frames, in step with the TV
        lda BANK+1
        jsr GameInit
        lda BANK+3
        jsr GuardSetUp
bottom  lda INTIM
        bmi main
        bne bottom

main    lda #2
        sta WSYNC
        sta VSYNC
        lda BANK+1
        jsr PlaceJack           ; two of the three sync lines; returns with A = 0
        sta WSYNC
        sta VSYNC
        lda #TOPTIME
        sta TIM64T
        lda RAM1K
        lda PAGE+0
        jsr ApplyEdits
        jsr Paint
        lda BANK+2
        jsr GuardDecideTop
        lda BANK+3
        jsr GuardThink
        lda PAGE+0
        lda RAM1K               ; the picture
waitTop lda INTIM
        bmi .late               ; ran out of time: carry on at once and lose one line, not fifty
        bne waitTop
.late
        sta WSYNC
        jsr DrawMap
        lda BANK+6
        jsr DrawBar
        lda #2
        sta VBLANK
        lda #BOTTIME
        sta TIM64T
        inc frame
        lda BANK+1              ; between pictures: think, then plan the next one
        jsr GameTick
        lda BANK+2
        jsr GuardTick
        bit jackDead
        bmi load
        lda BANK+3
        jsr GuardThink
        jmp bottom

        echo "fixed bank free:", $FFE0-*
        ds $FFE0-*,$EA
        ds $FFEC-$FFE0,$EA      ; bank switching addresses: nothing here may be read by accident
CapDark  .byte VIOLETDARK,VIOLETDARK,VIOLETDARK,VIOLETDARK,BLUEDARK,BLUEDARK,BLUEDARK,BLUEDARK
         .byte TEALDARK,TEALDARK,TEALDARK,TEALDARK,TEALDARK,TEALDARK
        ds $FFFA-*,$EA
        .word start,start,start
