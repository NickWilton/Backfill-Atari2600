; Backfill: an original dig-and-trap game for the Atari 2600
; 16 KB ROM + 2 KB RAM on an E7 cartridge. No processor in the cartridge.
        processor 6502
        include "defs.asm"
TOPTIME = 48                    ; blank time above and below the picture, in 64-cycle steps
BOTTIME = 32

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
        include "map.asm"
        include "plan.asm"
        include "tables.inc"
        echo "bank 1 free:", $F800-*
        ds $F800-*,$EA
        rend

; ==== Banks 2-6: not used yet ===============================================
        org $1000
        ds $3800-$1000,$EA

; ==== Always present: the screen, sprite painting and the main loop =========
        org $3800
        rorg $F800
        ds $200,$EA             ; hidden behind the 256-byte RAM window
        include "kernel.asm"
        include "paint.asm"

start   sei
        cld
        ldx #STACK
        txs
        lda #0
        ldx #$7F
.clear  sta $00,x               ; video chip
        cpx #STACK-$7F
        bcs .skip
        sta $80,x               ; variables, leaving the stack alone
.skip   dex
        bpl .clear
        lda #1
        sta CTRLPF              ; mirrored background
        jsr ClearShapes
        lda BANK+0
        jsr PowerOn
        jsr LoadLevel
        lda BANK+1
        jsr GameInit
        jsr PlanRows

main    lda #2
        sta WSYNC
        sta VSYNC
        sta WSYNC
        sta WSYNC
        lda #0
        sta WSYNC
        sta VSYNC
        lda #TOPTIME
        sta TIM64T
        lda RAM1K
        lda PAGE+0
        jsr ApplyEdits
        jsr Paint               ; leaves the 1 KB RAM mapped
        lda BANK+1
        jsr PlaceJack
        lda RAM1K               ; the picture
.top    lda INTIM
        bne .top
        sta WSYNC
        jsr DrawMap
        lda BANK+1
        jsr DrawHud
        ldx #8
.under  sta WSYNC
        dex
        bne .under
        lda #2
        sta VBLANK
        lda #BOTTIME
        sta TIM64T
        inc frame
        lda BANK+1              ; between pictures: think, then plan the next one
        jsr GameTick
        jsr PlanRows
.bottom lda INTIM
        bne .bottom
        jmp main

        echo "fixed bank free:", $FFE0-*
        ds $FFE0-*,$EA
        ds $FFFA-$FFE0,$EA      ; bank switching addresses
        .word start,start,start
