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
        mac farlights           ; bank 6 -> 0. Part of Tick: there is no room on the stack for one more call
        lda BANK+0
        jsr Lights
        lda BANK+6
        jmp TickOn
        endm
        mac fartext             ; bank 0 -> 5
        lda BANK+5
        jsr TextScreen
        lda BANK+0
        rts
        endm
        mac farbar              ; bank 5 -> 6
        lda BANK+6
        jsr DrawBar
        lda BANK+5
        rts
        endm
        mac farblack            ; bank 5 -> 0
        lda BANK+0
        jsr BlackFrame
        lda BANK+5
        rts
        endm
        mac farblack4           ; bank 4 -> 0
        lda BANK+0
        jsr BlackFrame
        lda BANK+4
        rts
        endm
        mac farbest             ; bank 6 -> 4
        lda BANK+4
        jsr KeepBest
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
        mac farbyte             ; bank 0 -> X, 4 or 5, and back again with a byte of a level
        lda BANK,x
        lda (ptr),y
        ldy BANK+0
        rts
        endm
        mac farscene            ; bank 6 -> 3
        lda BANK+3
        jsr Scene
        lda BANK+6
        rts
        endm
        mac fartunes            ; bank 0 -> 5 and back again
        lda BANK+0              ; read in bank 5: the next instruction comes from bank 0
        rts
        lda BANK+5              ; read in bank 0: the next instruction comes from bank 5
        jmp LookUp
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
FromTunes  = FARCALLS-32         ; bank 0 -> 5 and back, for the notes of the themes: see tunes.asm
ToTunes    = FromTunes+4
FarLights  = FARCALLS-22
FarBest    = FARCALLS-32
FarBlack   = FARCALLS-52
FarText    = FARCALLS-62
FarBlack4  = FARCALLS-42
FarBar     = FARCALLS-42
FarByte    = $F7F4              ; bank 0 -> 4 or 5, see unpack.asm. No RTS may be at $F7FF: the 6502 also reads the byte after
                                ; it, and reading $F800 changes the cartridge RAM

; ==== Bank 0: the level loader, the unpacker and the sound ================================
SOUNDAT = $F39C                 ; where the sound's code is matters to its timing, and so to the recorded solutions
        org 0
        rorg $F000
        include "levels.asm"
; The end of PowerOn (crossing.asm), which finds room here. X = $FF
        subroutine
ClearPage lda PAGE+0
        inx
        txa                     ; the best score, and the status bar, which is on show once before it is first drawn
.page0  sta PFTAB6-WP,x
        dex
        bne .page0
        rts
        echo "bank 0 free before the sound:", SOUNDAT-*
        ds SOUNDAT-*,$EA
        include "sound.asm"
        include "sound.inc"
        include "crossing.asm"
        include "unpack.asm"
        echo "bank 0 free:", FarText-*
        ds FarText-*,$EA
        fartext
        farblack
        farblack4
        fartunes
        farlights
        ds FARCALLS-*,$EA
        farbetween
        farsound
        farbyte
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
; The end of TryDig: no dig, but a clunk if there is something solid there. Not in the air, at a rope, an ember or an
; open hole, nor where the exit will be, which would give it away. Down here it doesn't move the code that runs in play:
; the guards' timing, and with it the recorded solutions, depend on where that is.
        subroutine
Refused lda offY                ; between two rows he hasn't picked a side
        bne .silent
        ldx digCol
        ldy digRow
        jsr GetTile
        cmp #T_FALSE
        beq .clunk
        cmp #T_STONE
        bcc .silent
        cmp #T_LADDER+1         ; stone, bedrock or a ladder
        bcs .silent
.clunk  lda PAGE+3
        lda #SND_CLUNK
        cmp SNDPOS              ; not over a more important sound
        bcc .silent
        sta SNDPOS-WP
        lda #0
        sta SNDLEFT-WP
.silent clc
        rts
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
; Jack is out of the level. If the next one is in the other place, the lights go down first
        subroutine
JackOut lda PAGE+3
        lda LEVEL
        cmp #LEVELS-1           ; the ending
        beq .now
        and #3
        cmp #3
        bne .now
        lda #FADE+LIGHTUP+1     ; (nothing to do in this frame yet: the guards have had their time from it)
        sta LIGHT-WP
        lda #LIGHTS
        sta hold
        bne .page
.now    lda #FINISHED
        sta jackDead
.page   lda PAGE+0
        rts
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
; For GuardSetUp in think.asm, which has no room for them
KindTint  .byte <GuardCol,<HotCol,<WatchCol,<HeavyCol
KindClimb .byte 0,HOTCLIMB,0,HEAVYCLIMB
; The speed of a Hothead
        subroutine
Hotter  clc
        adc #HOTTER
        cmp #HOTRUN
        bcc .rts
        lda #HOTRUN
        cmp GRUN
        bcs .rts
        lda GRUN                ; in the last round everybody is that fast
.rts    rts
        ds $F800-*,$EA
        rend

; ==== Bank 4: the levels, and the best score's SaveKey ========================
        org $2000
        rorg $F000
        include "savekey.asm"
        include "levels.inc"
        echo "bank 4 free:", FarBlack4-*, "and", FarByte-KeyEnd
        ds FarBlack4-*,$EA
        farblack4
        farbest
        keyrest
KeyEnd
        ds FarByte-*,$EA
        farbyte
        ds $F800-*,$EA
        rend

; ==== Bank 5: the ending, the notes and the screens of text ===================
        org $2800
        rorg $F000
        include "ending.asm"
        include "tunes.asm"
        include "tunes.inc"
        include "text.asm"
        echo "bank 5 free:", FarText-*
        ds FarText-*,$EA
        fartext
        farblack
        farbar
        fartunes
        ds FarStage-*,$EA
        farstage
        include "ending.inc"
        ds FarByte-*,$EA
        farbyte
        ds $F800-*,$EA
        rend

; ==== Bank 6: title, score, sound ===========================================
        org $3000
        rorg $F000
        include "logo.asm"
        barkernel DrawBar,HUD,10,BarCol
; The other way round than PutX (front.asm): keeps all that is on show but its L at LAST
        subroutine
Keep    ldx #10
.char   lda TEXT+1,x
        bit PAGE+0
        sta LAST-WP,x
        bit PAGE+3
        dex
        bpl .char
        rts
        echo "bank 6 free before the logo:", $F100-*
        ds $F100-*,$EA          ; the logo must start a page
        include "front.inc"
        include "front.asm"
        include "bar.inc"       ; (not before front.asm: where that is matters to its timing, and so to the recorded solutions)
        echo "bank 6 free:", FarBar-*
        ds FarBar-*,$EA
        farbar
        farbest
        farlights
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
        lda BANK+4
        jsr KeyLoad
        ifnconst FIRSTLEVEL     ; not with make play LEVEL=6
        ifnconst ENDING
        lda BANK+5
        jsr TextScreen          ; the credits
        endif
        endif
load    lda BANK+0
        jsr LoadLevel           ; about 15 black frames, in step with the TV
        lda BANK+1
        jsr GameInit
        lda BANK+3
        jsr GuardsReady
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
        ds $FFFA-*,$EA
        .word start,start,start
