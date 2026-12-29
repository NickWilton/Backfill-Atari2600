; Backfill: an original dig-and-trap game for the Atari 2600
; 16 KB ROM + 2 KB RAM on an E7 cartridge. No processor in the cartridge.
        processor 6502
        include "defs.asm"
        include "tiles.asm"
        include "rows.asm"
TOPTIME = 48                    ; blank time above and below the picture, in 64-cycle steps
BOTTIME = 41

; ==== Bank 0: levels and the code that unpacks them =========================
        org 0
        rorg $F000
        include "levels.asm"
        echo "bank 0 free:", $F800-*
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
        echo "bank 1 free:", $F800-*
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
        echo "bank 2 free:", $F800-*
        ds $F800-*,$EA
        rend

; ==== Bank 3: how guards choose where to go ==================================
        org $1800
        rorg $F000
        include "think.asm"
        mapreading T
        rowscans T,tRow,tCol,gCol,tCol
        echo "bank 3 free:", $F800-*
        ds $F800-*,$EA
        rend

; ==== Banks 4-6: not used yet ===============================================
        org $2000
        ds $3800-$2000,$EA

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
        jmp bottom

main    lda #2
        sta WSYNC
        sta VSYNC
        lda BANK+1
        jsr PlaceJack           ; two of the three sync lines
        lda #0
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
        bne waitTop
        sta WSYNC
        jsr DrawMap
        lda BANK+1
        jsr DrawHud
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
        lda BANK+1
        jsr PlanRows
        lda BANK+3
        jsr GuardThink
bottom  lda INTIM
        bne bottom
        jmp main

        echo "fixed bank free:", $FFE0-*
        ds $FFE0-*,$EA
        ds $FFEC-$FFE0,$EA      ; bank switching addresses: nothing here may be read by accident
CapDark  .byte $62,$62,$62,$62,$84,$84,$84,$84,$A4,$A4,$A4,$A4,$A4,$A4
        ds $FFFA-*,$EA
        .word start,start,start
